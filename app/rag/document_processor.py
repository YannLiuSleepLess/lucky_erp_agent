"""
文档处理器
负责文档的读取、解析和分块处理
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.rag.config import RAGConfig, get_rag_config
from app.utils.logger import get_logger

logger = get_logger("document_processor")


class DocumentProcessor:
    """文档处理器"""

    def __init__(self, config: Optional[RAGConfig] = None):
        """
        初始化文档处理器

        Args:
            config: RAG配置
        """
        self.config = config or get_rag_config()

        # 初始化文本分割器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )

    async def process_document(
        self,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        处理文档

        Args:
            file_path: 文件路径
            metadata: 文档元数据

        Returns:
            List[Document]: 分块后的文档列表
        """
        try:
            # 1. 读取文档
            content = await self._read_file(file_path)

            # 2. 分块处理
            chunks = self.text_splitter.split_text(content)

            # 3. 创建Document对象
            documents = [
                Document(
                    page_content=chunk,
                    metadata={
                        **(metadata or {}),
                        "source": file_path,
                        "chunk_index": idx,
                        "total_chunks": len(chunks),
                        "file_name": Path(file_path).name
                    }
                )
                for idx, chunk in enumerate(chunks)
            ]

            logger.info(
                f"成功处理文档: {file_path}",
                extra={
                    "file_path": file_path,
                    "total_chunks": len(chunks),
                    "chunk_size": self.config.chunk_size
                }
            )

            return documents

        except Exception as e:
            logger.error(
                f"处理文档失败: {file_path}",
                extra={
                    "file_path": file_path,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def _read_file(self, file_path: str) -> str:
        """
        读取文件内容

        Args:
            file_path: 文件路径

        Returns:
            str: 文件内容
        """
        file_ext = Path(file_path).suffix.lower()

        if file_ext == ".pdf":
            return await self._read_pdf(file_path)
        elif file_ext in [".docx", ".doc"]:
            return await self._read_word(file_path)
        elif file_ext in [".txt", ".md"]:
            return await self._read_text(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_ext}")

    async def _read_pdf(self, file_path: str) -> str:
        """
        读取PDF文件

        Args:
            file_path: 文件路径

        Returns:
            str: 文件内容
        """
        try:
            import PyPDF2

            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n\n"

                return text

        except Exception as e:
            logger.error(
                f"读取PDF文件失败: {file_path}",
                extra={
                    "file_path": file_path,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def _read_word(self, file_path: str) -> str:
        """
        读取Word文件

        Args:
            file_path: 文件路径

        Returns:
            str: 文件内容
        """
        try:
            from docx import Document as DocxDocument

            doc = DocxDocument(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n\n"

            return text

        except Exception as e:
            logger.error(
                f"读取Word文件失败: {file_path}",
                extra={
                    "file_path": file_path,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def _read_text(self, file_path: str) -> str:
        """
        读取文本文件

        Args:
            file_path: 文件路径

        Returns:
            str: 文件内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()

        except Exception as e:
            logger.error(
                f"读取文本文件失败: {file_path}",
                extra={
                    "file_path": file_path,
                    "error": str(e)
                },
                exc_info=True
            )
            raise
