from src.etl_framework.application.component_registry import ComponentRegistry
from src.etl_framework.domain.components import DataSource
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.components import DataSink


class ComponentFactory:
    """Nhà máy đăng ký và khởi tạo nguồn, biến đổi, đích"""
    def __init__(self):
        self.source_registry = ComponentRegistry(DataSource, "source_id")
        self.transformer_registry = ComponentRegistry(DataTransformer, "transformer_id")
        self.sink_registry = ComponentRegistry(DataSink, "sink_id")

    def register_source(self, type_name, cls):
        """Đăng ký loại nguồn dữ liệu"""
        self.source_registry.register(type_name, cls)

    def register_transformer(self, type_name, cls):
        """Đăng ký loại bước biến đổi"""
        self.transformer_registry.register(type_name, cls)

    def register_sink(self, type_name, cls):
        """Đăng ký loại đích xuất dữ liệu"""
        self.sink_registry.register(type_name, cls)

    def create_source(self, config):
        """Tạo đối tượng nguồn từ cấu hình"""
        return self.source_registry.create(config)

    def create_transformer(self, config):
        """Tạo đối tượng biến đổi từ cấu hình"""
        return self.transformer_registry.create(config)

    def create_sink(self, config):
        """Tạo đối tượng đích từ cấu hình"""
        return self.sink_registry.create(config)
