from fastmcp.exceptions import ToolError
from pathlib import Path


class FileSystemTools:
    def __init__(
            self,
            base_dir: str,
            max_items: int
    ):
        self.base_dir = Path(base_dir)
        self.max_items = max_items

    def create_file(
            self,
            rel_path: str,
            content: str,
            overwrite: bool = False
    ) -> str:
        """
        Создает или обновляет Markdown или текстовый файл с заданным содержимым.

        Автоматически создает все необходимые родительские директории.

        **Параметры:**
        - rel_path (str): Относительный путь к файлу внутри базовой директории. 
          Пример: 'reports/Q3_2025/summary.md' или 'code_snippets/test_func.md'.
        - content (str): Текстовое содержимое, которое нужно записать в файл.
        - overwrite (bool, optional): Если True, перезаписывает существующий файл. По умолчанию False.

        **Возвращаемый формат (str):**
        Строка с подтверждением успеха и URI для доступа к новому ресурсу, например:
        "Файл 'reports/summary.md' успешно создан. URI: file://reports/summary.md"
        """
        file_path = self.base_dir / rel_path
        try:
            file_path.resolve().relative_to(self.base_dir.resolve())
        except ValueError:
            raise PermissionError(f"Ошибка: Доступ по пути '{rel_path}' вне базовой директории запрещён")
        
        if file_path.exists() and not overwrite:
            raise FileExistsError(f"Ошибка: Файл '{rel_path}' уже существует. Установите overwrite = True для перезаписи")

        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
        except Exception as e:
            raise ToolError(f"Ошибка при записи файла '{rel_path}': {e}")

        return f"Файл '{rel_path}' успешно создан. URI: file://{rel_path}"

    def create_directory(
            self,
            rel_path: str,
    ) -> str:
        """
        Создает новую директорию (папку), включая все родительские папки при необходимости.

        Если директория уже существует, операция считается успешной (идемпотентность).

        **Параметры:**
        - rel_path (str): Относительный путь к создаваемой директории. 
          Пример: 'reports/Q4_2025'.

        **Возвращаемый формат (str):**
        Строка с подтверждением того, что директория теперь существует.
        """
        dir_path = self.base_dir / rel_path
        try:
            dir_path.resolve().relative_to(self.base_dir.resolve())
        except ValueError:
            raise PermissionError(f"Ошибка: Доступ по пути '{rel_path}' вне базовой директории запрещён")
        
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            return f"Директория '{rel_path}' успешно создана"
        except Exception as e:
            raise ToolError(f"Ошибка при создании директории '{rel_path}': {e}")

    def list_directory_content(
            self,
            rel_path: str
    ) -> dict:
        """
        Отображает структурированный список файлов и папок в указанной директории.
 
        Результат ограничивается максимальным количеством элементов ({self.max_items}), 
        чтобы избежать перегрузки контекста.

        **Параметры:**
        - rel_path (str, optional): Относительный путь к директории для сканирования.

        **Возвращаемый формат (dict):**
            ключ — имена файлов/папок
            значение — их тип ('file', 'directory').

        Если содержимое было обрезано, добавляется поле "_truncated_".
        """
        dir_path = self.base_dir / rel_path
        try:
            dir_path.resolve().relative_to(self.base_dir.resolve())
        except ValueError:
            raise PermissionError(f"Ошибка: Доступ по пути '{rel_path}' вне базовой директории запрещён")
        
        if not dir_path.is_dir():
            raise NotADirectoryError(f"Ошибка: '{rel_path}' не является директорией")
        
        counter = 0
        content_dict = {}
        for p in dir_path.iterdir():
            if counter > self.max_items:
                content_dict["_truncated_"] = f"True (Показано {self.max_items} из {len(list(dir_path.iterdir()))} элементов)"
                break
            if p.is_dir():
                content_dict[p.name] = "directory"
                counter += 1
            elif p.is_file():
                content_dict[p.name] = "file"
                counter += 1
        
        return content_dict
