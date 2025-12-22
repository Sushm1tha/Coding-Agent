"""
File Tools for handling CSV, Excel, and other file operations.
"""
import os
import json
from typing import Optional, Dict, Any, List, Union
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_client import LLMClient


class FileTools:
    """Tools for file operations, especially CSV and Excel files."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize FileTools.

        Args:
            llm_client: Optional LLM client for data analysis code generation.
        """
        self.llm = llm_client or LLMClient()
        self._ensure_dependencies()

    def _ensure_dependencies(self):
        """Check and import required dependencies."""
        try:
            import pandas as pd
            self.pd = pd
        except ImportError:
            raise ImportError("pandas is required. Run: pip install pandas")

        try:
            import openpyxl
            self.openpyxl = openpyxl
        except ImportError:
            print("Warning: openpyxl not installed. Excel .xlsx support limited.")
            self.openpyxl = None

    def read_csv(
        self,
        file_path: str,
        encoding: str = "utf-8",
        delimiter: str = ",",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Read a CSV file and return its contents.

        Args:
            file_path: Path to the CSV file.
            encoding: File encoding.
            delimiter: Column delimiter.
            **kwargs: Additional pandas read_csv arguments.

        Returns:
            Dict with 'data', 'columns', 'shape', 'dtypes', 'preview'.
        """
        try:
            df = self.pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                **kwargs
            )

            return {
                "success": True,
                "data": df,
                "columns": list(df.columns),
                "shape": df.shape,
                "dtypes": df.dtypes.to_dict(),
                "preview": df.head(10).to_dict(),
                "summary": df.describe().to_dict(),
                "file_path": file_path
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }

    def read_excel(
        self,
        file_path: str,
        sheet_name: Union[str, int] = 0,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Read an Excel file and return its contents.

        Args:
            file_path: Path to the Excel file.
            sheet_name: Sheet name or index to read.
            **kwargs: Additional pandas read_excel arguments.

        Returns:
            Dict with 'data', 'columns', 'shape', 'dtypes', 'preview', 'sheets'.
        """
        try:
            # Get all sheet names
            xl = self.pd.ExcelFile(file_path)
            sheet_names = xl.sheet_names

            # Read specified sheet
            df = self.pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)

            return {
                "success": True,
                "data": df,
                "columns": list(df.columns),
                "shape": df.shape,
                "dtypes": df.dtypes.to_dict(),
                "preview": df.head(10).to_dict(),
                "summary": df.describe().to_dict(),
                "sheets": sheet_names,
                "current_sheet": sheet_name,
                "file_path": file_path
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }

    def write_csv(
        self,
        data: Any,
        file_path: str,
        index: bool = False,
        encoding: str = "utf-8",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Write data to a CSV file.

        Args:
            data: DataFrame or dict-like data to write.
            file_path: Output file path.
            index: Whether to include index.
            encoding: File encoding.
            **kwargs: Additional pandas to_csv arguments.

        Returns:
            Dict with 'success' and 'file_path'.
        """
        try:
            if not isinstance(data, self.pd.DataFrame):
                data = self.pd.DataFrame(data)

            data.to_csv(file_path, index=index, encoding=encoding, **kwargs)

            return {
                "success": True,
                "file_path": file_path,
                "rows_written": len(data)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }

    def write_excel(
        self,
        data: Any,
        file_path: str,
        sheet_name: str = "Sheet1",
        index: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Write data to an Excel file.

        Args:
            data: DataFrame or dict-like data to write.
            file_path: Output file path.
            sheet_name: Name of the sheet.
            index: Whether to include index.
            **kwargs: Additional pandas to_excel arguments.

        Returns:
            Dict with 'success' and 'file_path'.
        """
        try:
            if not isinstance(data, self.pd.DataFrame):
                data = self.pd.DataFrame(data)

            data.to_excel(file_path, sheet_name=sheet_name, index=index, **kwargs)

            return {
                "success": True,
                "file_path": file_path,
                "rows_written": len(data),
                "sheet_name": sheet_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get information about a file.

        Args:
            file_path: Path to the file.

        Returns:
            Dict with file information.
        """
        path = Path(file_path)

        if not path.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}"
            }

        stats = path.stat()

        return {
            "success": True,
            "file_path": str(path.absolute()),
            "name": path.name,
            "extension": path.suffix,
            "size_bytes": stats.st_size,
            "size_readable": self._format_size(stats.st_size),
            "is_file": path.is_file(),
            "is_dir": path.is_dir(),
            "exists": path.exists()
        }

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"

    def analyze_data(
        self,
        file_path: str,
        analysis_request: str
    ) -> Dict[str, Any]:
        """
        Analyze data from a file using AI-generated code.

        Args:
            file_path: Path to the data file.
            analysis_request: What analysis to perform.

        Returns:
            Dict with 'code' and 'explanation'.
        """
        # Determine file type and read
        path = Path(file_path)
        if path.suffix.lower() == ".csv":
            file_info = self.read_csv(file_path)
        elif path.suffix.lower() in [".xlsx", ".xls"]:
            file_info = self.read_excel(file_path)
        else:
            return {
                "success": False,
                "error": f"Unsupported file type: {path.suffix}"
            }

        if not file_info.get("success"):
            return file_info

        # Build data description
        data_description = f"""
File: {file_path}
Columns: {file_info['columns']}
Shape: {file_info['shape']} (rows, columns)
Data types: {file_info['dtypes']}
"""

        # Generate analysis code
        code = self.llm.analyze_data(data_description, analysis_request)

        return {
            "success": True,
            "code": code,
            "data_info": {
                "columns": file_info["columns"],
                "shape": file_info["shape"],
                "dtypes": file_info["dtypes"]
            },
            "file_path": file_path
        }

    def generate_data_transformation_code(
        self,
        file_path: str,
        transformation: str
    ) -> Dict[str, Any]:
        """
        Generate code to transform data.

        Args:
            file_path: Path to the data file.
            transformation: Description of the transformation needed.

        Returns:
            Dict with 'code'.
        """
        # Get file info
        path = Path(file_path)
        if path.suffix.lower() == ".csv":
            file_info = self.read_csv(file_path)
        elif path.suffix.lower() in [".xlsx", ".xls"]:
            file_info = self.read_excel(file_path)
        else:
            return {
                "success": False,
                "error": f"Unsupported file type: {path.suffix}"
            }

        if not file_info.get("success"):
            return file_info

        prompt = f"""Generate Python code to transform data from the following file:

File: {file_path}
Columns: {file_info['columns']}
Data types: {file_info['dtypes']}

Transformation required: {transformation}

Requirements:
- Use pandas for data manipulation
- Include error handling
- Add comments explaining each step
- Save the result to a new file

Provide complete, runnable Python code.
"""

        code = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are a data engineering expert. Generate clean, efficient pandas code."
        )

        return {
            "success": True,
            "code": code,
            "file_path": file_path
        }

    def merge_files(
        self,
        file_paths: List[str],
        output_path: str,
        merge_type: str = "concat"
    ) -> Dict[str, Any]:
        """
        Merge multiple CSV/Excel files.

        Args:
            file_paths: List of file paths to merge.
            output_path: Output file path.
            merge_type: Type of merge ('concat' for vertical, 'join' for horizontal).

        Returns:
            Dict with 'success' and merge info.
        """
        try:
            dataframes = []

            for fp in file_paths:
                path = Path(fp)
                if path.suffix.lower() == ".csv":
                    df = self.pd.read_csv(fp)
                elif path.suffix.lower() in [".xlsx", ".xls"]:
                    df = self.pd.read_excel(fp)
                else:
                    return {
                        "success": False,
                        "error": f"Unsupported file type: {path.suffix}"
                    }
                dataframes.append(df)

            if merge_type == "concat":
                result = self.pd.concat(dataframes, ignore_index=True)
            else:
                result = dataframes[0]
                for df in dataframes[1:]:
                    result = result.merge(df)

            # Write output
            output_ext = Path(output_path).suffix.lower()
            if output_ext == ".csv":
                result.to_csv(output_path, index=False)
            else:
                result.to_excel(output_path, index=False)

            return {
                "success": True,
                "output_path": output_path,
                "files_merged": len(file_paths),
                "result_shape": result.shape
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def filter_data(
        self,
        file_path: str,
        conditions: Dict[str, Any],
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Filter data based on conditions.

        Args:
            file_path: Path to the data file.
            conditions: Dict of column: value or column: {operator: value}.
            output_path: Optional output path for filtered data.

        Returns:
            Dict with filtered data info.
        """
        try:
            path = Path(file_path)
            if path.suffix.lower() == ".csv":
                df = self.pd.read_csv(file_path)
            elif path.suffix.lower() in [".xlsx", ".xls"]:
                df = self.pd.read_excel(file_path)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported file type: {path.suffix}"
                }

            # Apply filters
            for column, condition in conditions.items():
                if isinstance(condition, dict):
                    op = list(condition.keys())[0]
                    value = condition[op]
                    if op == "eq":
                        df = df[df[column] == value]
                    elif op == "ne":
                        df = df[df[column] != value]
                    elif op == "gt":
                        df = df[df[column] > value]
                    elif op == "lt":
                        df = df[df[column] < value]
                    elif op == "gte":
                        df = df[df[column] >= value]
                    elif op == "lte":
                        df = df[df[column] <= value]
                    elif op == "contains":
                        df = df[df[column].str.contains(value, na=False)]
                    elif op == "in":
                        df = df[df[column].isin(value)]
                else:
                    df = df[df[column] == condition]

            result = {
                "success": True,
                "original_rows": len(self.pd.read_csv(file_path) if path.suffix.lower() == ".csv" else self.pd.read_excel(file_path)),
                "filtered_rows": len(df),
                "data": df,
                "preview": df.head(10).to_dict()
            }

            if output_path:
                if Path(output_path).suffix.lower() == ".csv":
                    df.to_csv(output_path, index=False)
                else:
                    df.to_excel(output_path, index=False)
                result["output_path"] = output_path

            return result
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_column_stats(self, file_path: str, column: str) -> Dict[str, Any]:
        """
        Get statistics for a specific column.

        Args:
            file_path: Path to the data file.
            column: Column name.

        Returns:
            Dict with column statistics.
        """
        try:
            path = Path(file_path)
            if path.suffix.lower() == ".csv":
                df = self.pd.read_csv(file_path)
            elif path.suffix.lower() in [".xlsx", ".xls"]:
                df = self.pd.read_excel(file_path)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported file type: {path.suffix}"
                }

            if column not in df.columns:
                return {
                    "success": False,
                    "error": f"Column '{column}' not found. Available: {list(df.columns)}"
                }

            col = df[column]
            stats = {
                "success": True,
                "column": column,
                "dtype": str(col.dtype),
                "count": int(col.count()),
                "null_count": int(col.isnull().sum()),
                "unique_count": int(col.nunique())
            }

            if col.dtype in ["int64", "float64"]:
                stats.update({
                    "mean": float(col.mean()),
                    "median": float(col.median()),
                    "std": float(col.std()),
                    "min": float(col.min()),
                    "max": float(col.max()),
                    "quartiles": {
                        "25%": float(col.quantile(0.25)),
                        "50%": float(col.quantile(0.50)),
                        "75%": float(col.quantile(0.75))
                    }
                })
            else:
                stats["top_values"] = col.value_counts().head(10).to_dict()

            return stats
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def read_code_file(self, file_path: str) -> Dict[str, Any]:
        """
        Read a code file.

        Args:
            file_path: Path to the code file.

        Returns:
            Dict with file content and info.
        """
        try:
            path = Path(file_path)

            if not path.exists():
                return {
                    "success": False,
                    "error": f"File not found: {file_path}"
                }

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            return {
                "success": True,
                "content": content,
                "file_path": str(path.absolute()),
                "extension": path.suffix,
                "lines": len(content.split("\n")),
                "size": len(content)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def write_code_file(
        self,
        file_path: str,
        content: str,
        create_dirs: bool = True
    ) -> Dict[str, Any]:
        """
        Write content to a code file.

        Args:
            file_path: Path to write to.
            content: Content to write.
            create_dirs: Whether to create parent directories.

        Returns:
            Dict with success status.
        """
        try:
            path = Path(file_path)

            if create_dirs:
                path.parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)

            return {
                "success": True,
                "file_path": str(path.absolute()),
                "bytes_written": len(content)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
