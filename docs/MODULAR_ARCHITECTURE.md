# 🏗️ Modular Architecture Documentation

## Overview

The Enhanced Inventory Bot has been refactored into a modular architecture that separates concerns, improves maintainability, and enables scalable development. This document provides a comprehensive guide to the new modular structure.

## 📁 Directory Structure

```
src/
├── core/                    # Core business logic
│   ├── __init__.py
│   ├── question_classifier.py    # Question classification logic
│   ├── business_context.py       # Business context and templates
│   └── hybrid_router.py          # Question routing system
├── data/                    # Data handling and processing
│   ├── __init__.py
│   ├── rag_handler.py           # RAG system for data queries
│   ├── data_processor.py        # Excel/CSV data processing
│   └── store_manager.py         # Multi-store data management
├── ai/                      # AI and ML components
│   ├── __init__.py
│   ├── ollama_client.py         # Ollama integration
│   ├── strategy_engine.py       # Business strategy processing
│   └── response_generator.py    # Response formatting and generation
├── ui/                      # User interface components
│   ├── __init__.py
│   ├── chat_interface.py        # Chat UI components
│   ├── file_uploader.py         # File upload interface
│   └── dashboard.py             # Analytics dashboard
├── utils/                   # Utility modules
│   ├── __init__.py
│   ├── config.py               # Configuration management
│   ├── logger.py               # Logging utilities
│   └── validators.py           # Input validation
└── main.py                  # Main application entry point
```

## 🔧 Core Modules

### Question Classifier (`core/question_classifier.py`)

**Purpose**: Classifies user questions into data, strategy, or general categories.

**Key Features**:

- Keyword-based classification
- Pattern matching with regex
- Confidence scoring
- Multi-intent support
- Custom keyword addition

**Usage**:

```python
from core.question_classifier import QuestionClassifier

classifier = QuestionClassifier()
result = classifier.classify("What's my current stock level?")
# Returns: ClassificationResult(category="data_query", confidence=0.85, ...)
```

**Dependencies**: None (pure Python)

### Business Context Manager (`core/business_context.py`)

**Purpose**: Manages business templates and context for strategy queries.

**Key Features**:

- 3 built-in business templates (Profit Maximization, Supplier Negotiation, Holiday Planning)
- Dynamic context generation from store data
- Template variable substitution
- Custom template support

**Usage**:

```python
from core.business_context import BusinessContextManager

context_manager = BusinessContextManager()
store_context = context_manager.get_store_context(store_data)
template = context_manager.get_template("profit_maximization")
```

**Dependencies**: `pandas`, `datetime`

### Hybrid Router (`core/hybrid_router.py`)

**Purpose**: Routes questions to appropriate handlers based on classification.

**Key Features**:

- Question routing logic
- Handler coordination
- Fallback mechanisms
- Response combination

**Usage**:

```python
from core.hybrid_router import HybridRouter

router = HybridRouter(rag_handler, strategy_engine, general_handler)
result = router.process_question(question, store_data)
```

**Dependencies**: `core.question_classifier`, `core.business_context`

## 📊 Data Modules

### RAG Handler (`data/rag_handler.py`)

**Purpose**: Handles data queries using Retrieval-Augmented Generation.

**Key Features**:

- ChromaDB vector storage
- Document processing and chunking
- Similarity search
- Response generation

**Usage**:

```python
from data.rag_handler import RAGHandler

rag_handler = RAGHandler()
rag_handler.initialize(inventory_data)
response = rag_handler.process_query("What's my stock level?")
```

**Dependencies**: `langchain`, `chromadb`, `pandas`

### Data Processor (`data/data_processor.py`)

**Purpose**: Processes and validates Excel/CSV data files.

**Key Features**:

- File loading and validation
- Data cleaning and transformation
- Column type conversion
- Data quality assessment

**Usage**:

```python
from data.data_processor import DataProcessor

processor = DataProcessor()
df, errors = processor.load_inventory_data("inventory.xlsx")
summary = processor.get_data_summary(df)
```

**Dependencies**: `pandas`, `numpy`

### Store Manager (`data/store_manager.py`)

**Purpose**: Manages multi-store data isolation and configuration.

**Key Features**:

- Store creation and management
- Data isolation per store
- Store configuration
- Backup and restore

**Usage**:

```python
from data.store_manager import StoreManager

store_manager = StoreManager()
store_manager.create_store("store1", "Main Store", "retail")
store_manager.load_store("store1")
```

**Dependencies**: `pandas`, `json`, `os`

## 🤖 AI Modules

### Ollama Client (`ai/ollama_client.py`)

**Purpose**: Integrates with local Ollama for LLM inference.

**Key Features**:

- Model management
- Text generation
- Streaming responses
- Health monitoring

**Usage**:

```python
from ai.ollama_client import OllamaClient

client = OllamaClient()
models = client.get_available_models()
response = client.generate_text("Hello world")
```

**Dependencies**: `requests`, `aiohttp`

### Strategy Engine (`ai/strategy_engine.py`)

**Purpose**: Processes strategy queries using business templates and Ollama.

**Key Features**:

- Template processing
- Variable generation
- Ollama integration
- Response enhancement

**Usage**:

```python
from ai.strategy_engine import StrategyEngine

engine = StrategyEngine(ollama_client)
response = engine.process_strategy_query(question, template_name, context, data)
```

**Dependencies**: `ai.ollama_client`, `core.business_context`

### Response Generator (`ai/response_generator.py`)

**Purpose**: Formats and generates responses for different query types.

**Key Features**:

- Response formatting
- Content validation
- Error handling
- Metadata inclusion

**Usage**:

```python
from ai.response_generator import ResponseGenerator, ResponseType

generator = ResponseGenerator()
response = generator.generate_response(content, ResponseType.DATA_QUERY)
```

**Dependencies**: `datetime`, `re`

## 🎨 UI Modules

### Chat Interface (`ui/chat_interface.py`)

**Purpose**: Provides Streamlit chat interface components.

**Key Features**:

- Real-time chat UI
- Message history
- Typing indicators
- Session management

**Usage**:

```python
from ui.chat_interface import ChatInterface

chat = ChatInterface()
user_message = chat.render_chat_interface(on_message_send=callback)
```

**Dependencies**: `streamlit`, `uuid`

### File Uploader (`ui/file_uploader.py`)

**Purpose**: Handles file upload and validation UI.

**Key Features**:

- Drag-and-drop upload
- File validation
- Progress tracking
- Upload history

**Usage**:

```python
from ui.file_uploader import FileUploader

uploader = FileUploader()
result = uploader.render_file_uploader()
```

**Dependencies**: `streamlit`, `pandas`

### Dashboard (`ui/dashboard.py`)

**Purpose**: Provides analytics dashboard and metrics display.

**Key Features**:

- Key metrics display
- Interactive charts
- Store management
- Real-time updates

**Usage**:

```python
from ui.dashboard import Dashboard

dashboard = Dashboard()
dashboard.render_main_dashboard(store_data)
```

**Dependencies**: `streamlit`, `plotly`, `pandas`

## 🔧 Utility Modules

### Configuration Manager (`utils/config.py`)

**Purpose**: Manages application configuration and settings.

**Key Features**:

- YAML configuration loading
- Environment variable support
- Store-specific settings
- Configuration validation

**Usage**:

```python
from utils.config import Config

config = Config()
value = config.get("ollama.base_url")
config.set("custom.setting", "value")
```

**Dependencies**: `yaml`, `os`

### Logger (`utils/logger.py`)

**Purpose**: Provides structured logging with context and performance tracking.

**Key Features**:

- Structured JSON logging
- Context-aware logging
- Performance tracking
- Log rotation

**Usage**:

```python
from utils.logger import Logger

logger = Logger()
logger.info("Message", user_id="123", operation="test")
logger.log_performance("operation", 100.0)
```

**Dependencies**: `logging`, `json`

### Validators (`utils/validators.py`)

**Purpose**: Provides comprehensive input validation and security checks.

**Key Features**:

- File validation
- Data format validation
- Security checks
- Input sanitization

**Usage**:

```python
from utils.validators import InputValidator

validator = InputValidator()
result = validator.validate_file("data.xlsx")
```

**Dependencies**: `pandas`, `magic`, `re`

## 🔄 Module Interactions

### Data Flow

1. **User Input** → Chat Interface
2. **Question Classification** → Question Classifier
3. **Routing Decision** → Hybrid Router
4. **Data Processing** → RAG Handler or Strategy Engine
5. **Response Generation** → Response Generator
6. **UI Display** → Chat Interface

### Dependencies

```mermaid
graph TD
    A[main.py] --> B[core/]
    A --> C[data/]
    A --> D[ai/]
    A --> E[ui/]
    A --> F[utils/]

    B --> B1[question_classifier.py]
    B --> B2[business_context.py]
    B --> B3[hybrid_router.py]

    C --> C1[rag_handler.py]
    C --> C2[data_processor.py]
    C --> C3[store_manager.py]

    D --> D1[ollama_client.py]
    D --> D2[strategy_engine.py]
    D --> D3[response_generator.py]

    E --> E1[chat_interface.py]
    E --> E2[file_uploader.py]
    E --> E3[dashboard.py]

    F --> F1[config.py]
    F --> F2[logger.py]
    F --> F3[validators.py]

    B3 --> C1
    B3 --> D2
    D2 --> D1
    D2 --> B2
```

## 🚀 Getting Started

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Ollama (for AI features)
# Follow Ollama installation guide for your OS
```

### 2. Configuration

```bash
# Create configuration file
cp config.yaml.example config.yaml

# Edit configuration
nano config.yaml
```

### 3. Running the Application

```bash
# Run main application
python src/main.py

# Or use Streamlit directly
streamlit run src/main.py
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_integration.py

# Run with coverage
pytest --cov=src tests/
```

### Test Structure

```
tests/
├── test_question_classifier.py
├── test_business_context.py
├── test_hybrid_router.py
├── test_rag_handler.py
├── test_data_processor.py
├── test_store_manager.py
├── test_ollama_client.py
├── test_strategy_engine.py
├── test_response_generator.py
├── test_chat_interface.py
├── test_file_uploader.py
├── test_dashboard.py
├── test_config.py
├── test_logger.py
├── test_validators.py
└── test_integration.py
```

## 📈 Performance Considerations

### Memory Management

- **RAG Handler**: Uses ChromaDB for efficient vector storage
- **Data Processor**: Processes data in chunks to manage memory
- **Store Manager**: Isolates data per store to prevent memory bloat

### Caching

- **Question Classifier**: Caches classification results
- **Business Context**: Caches template processing
- **Ollama Client**: Caches model information

### Optimization

- **Lazy Loading**: Modules are loaded only when needed
- **Connection Pooling**: Reuses database connections
- **Async Processing**: Non-blocking operations where possible

## 🔒 Security Features

### Input Validation

- **File Validation**: Checks file types, sizes, and content
- **Data Sanitization**: Removes potentially dangerous content
- **SQL Injection Protection**: Validates input patterns

### Access Control

- **Store Isolation**: Data is isolated per store
- **Permission Checks**: Validates user permissions
- **Audit Logging**: Logs all operations

## 🛠️ Development Guidelines

### Code Standards

- **Type Hints**: All functions must have type hints
- **Docstrings**: All public methods must have docstrings
- **Error Handling**: Comprehensive error handling required
- **Logging**: All operations must be logged

### Module Design

- **Single Responsibility**: Each module has one clear purpose
- **Loose Coupling**: Modules depend on interfaces, not implementations
- **High Cohesion**: Related functionality is grouped together
- **Dependency Injection**: Dependencies are injected, not hardcoded

### Testing Requirements

- **Unit Tests**: Each module must have unit tests
- **Integration Tests**: Cross-module functionality must be tested
- **Coverage**: Minimum 80% code coverage required
- **Performance Tests**: Critical paths must have performance tests

## 📚 API Documentation

### Core APIs

#### Question Classifier

```python
class QuestionClassifier:
    def classify(self, question: str) -> ClassificationResult
    def is_data_question(self, question: str) -> bool
    def is_strategy_question(self, question: str) -> bool
```

#### Business Context Manager

```python
class BusinessContextManager:
    def get_store_context(self, store_data: Dict) -> StoreContext
    def get_template(self, template_name: str) -> BusinessTemplate
    def process_template(self, template_name: str, variables: Dict) -> str
```

#### Hybrid Router

```python
class HybridRouter:
    def process_question(self, question: str, store_data: Dict) -> Dict
    def set_handlers(self, rag_handler, strategy_engine, general_handler)
```

### Data APIs

#### RAG Handler

```python
class RAGHandler:
    def initialize(self, inventory_data: pd.DataFrame) -> bool
    def process_query(self, question: str) -> str
    def get_stats(self) -> Dict
```

#### Data Processor

```python
class DataProcessor:
    def load_inventory_data(self, file_path: str) -> Tuple[pd.DataFrame, List[str]]
    def validate_and_clean_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]
    def get_data_summary(self, df: pd.DataFrame) -> Dict
```

### AI APIs

#### Ollama Client

```python
class OllamaClient:
    def generate_text(self, prompt: str, model: str = None) -> str
    def is_available(self) -> bool
    def get_available_models(self) -> List[OllamaModel]
```

#### Strategy Engine

```python
class StrategyEngine:
    def process_strategy_query(self, question: str, template_name: str,
                             strategy_context: str, inventory_data: pd.DataFrame) -> str
    def get_available_templates(self) -> List[str]
```

## 🔄 Migration Guide

### From Monolithic to Modular

1. **Backup Existing Code**: Save current `inventory_bot_enhanced.py`
2. **Install Dependencies**: Install new requirements
3. **Update Imports**: Change import statements to use new modules
4. **Test Functionality**: Verify all features work with new structure
5. **Update Configuration**: Migrate settings to new config system

### Breaking Changes

- **Import Paths**: All imports now use module paths
- **Configuration**: Settings are now in YAML format
- **Data Storage**: Store data is now isolated per store
- **API Changes**: Some method signatures have changed

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all modules are in the correct directory
2. **Dependency Issues**: Install all required packages
3. **Configuration Errors**: Check YAML syntax and file paths
4. **Ollama Connection**: Ensure Ollama is running and accessible

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python src/main.py

# Enable verbose output
python -v src/main.py
```

### Log Files

- **Application Logs**: `./logs/app.log`
- **Error Logs**: Check stderr output
- **Performance Logs**: Available through logger stats

## 📞 Support

### Getting Help

1. **Check Logs**: Review log files for error messages
2. **Run Tests**: Execute test suite to identify issues
3. **Documentation**: Consult this guide and code comments
4. **Issues**: Report bugs and feature requests

### Contributing

1. **Fork Repository**: Create your own fork
2. **Create Branch**: Make changes in a feature branch
3. **Write Tests**: Add tests for new functionality
4. **Submit PR**: Create pull request with description

---

**Built with ❤️ for Enhanced Inventory Management**
