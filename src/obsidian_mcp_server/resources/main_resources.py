from pathlib import Path
from fastmcp.exceptions import ToolError


class ObsidianResources:
    def __init__(
            self,
            base_dir: str,
            base_template_dir: str
    ):
        self.base_dir = Path(base_dir)
        self.base_template_dir = Path(base_template_dir)
    
    def get_report_template(self) -> str:
        """
        Предоставляет базовый шаблон Markdown для составления отчета по анализу статьи.

        **URI:** template://article-analysis
        **Возвращаемый формат:** str (текст в формате Markdown)
        """
        source_path = self.base_template_dir / "report_template.md"
        return source_path.read_text(encoding="utf-8")
    
    def get_code_snippet_template(self) -> str:
        """
        Предоставляет шаблон Markdown для оформления code-snippet.

        **URI:** template://code-snippet
        **Возвращаемый формат:** str (текст в формате Markdown)
        """
        source_path = self.base_template_dir / "code_snippet_template.md"
        return source_path.read_text(encoding="utf-8")
    
    def read_file(self, rel_path: str) -> str:
        """
        Предоставляет содержимое файла по относительному пути.

        **URI:** file://{относительный/путь/к/файлу}
        **Пример:** read_resource("file://reports/report_2025.md")
        **Возвращаемый формат:** str (текстовое содержимое файла)
        """
        source_path = self.base_dir / rel_path
        try:
            source_path.resolve().relative_to(self.base_dir.resolve())
        except ValueError:
            raise PermissionError(f"Доступ к файлу '{rel_path}' вне базовой директории запрещён")
        
        try:
            return source_path.read_text(encoding="utf-8")
        except Exception as e:
            raise ToolError(f"Ошибка при чтении файла '{rel_path}': {e}")
