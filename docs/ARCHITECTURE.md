# 🏗️ Enhanced Inventory Bot - Architecture Documentation

## 📋 Project Overview

A hybrid AI inventory management system that combines RAG (Retrieval-Augmented Generation) for data queries with TinyLlama for strategy recommendations.

## 🎯 Core Components

### 1. Hybrid Intelligence System

- **Question Classifier**: Routes questions to appropriate handlers
- **RAG Path**: Data queries using LangChain + Excel data
- **Strategy Path**: Business recommendations using TinyLlama + templates
- **Fallback**: General conversation handling

### 2. Multi-Store Architecture

- **Store Isolation**: Separate data per store
- **Configuration Management**: Store-specific settings
- **Data Processing**: Excel file handling and validation

### 3. User Interface

- **Streamlit Dashboard**: Main application interface
- **Chat Interface**: Real-time bot interaction
- **File Uploader**: Excel/CSV file management
- **Analytics**: Store-specific metrics and insights

## 📁 Module Structure

```
src/
├── core/                    # Core business logic
│   ├── question_classifier.py    # Question classification
│   ├── business_context.py       # Business context & templates
│   └── hybrid_router.py         # Main routing logic
├── data/                    # Data handling
│   ├── rag_handler.py           # RAG implementation
│   ├── data_processor.py        # Excel processing
│   └── store_manager.py         # Multi-store management
├── ai/                      # AI integrations
│   ├── ollama_client.py         # TinyLlama client
│   ├── strategy_engine.py       # Strategy templates
│   └── response_generator.py    # Response formatting
├── ui/                      # User interface
│   ├── chat_interface.py        # Chat components
│   ├── file_uploader.py         # File upload UI
│   └── dashboard.py             # Main dashboard
├── utils/                   # Utilities
│   ├── config.py                # Configuration
│   ├── logger.py                # Logging
│   └── validators.py            # Input validation
└── main.py                  # Application entry point
```

## 🔄 Data Flow

### 1. Question Processing

```
User Question → Question Classifier → Router → Handler → Response
```

### 2. Data Query Flow

```
Data Question → RAG Handler → Vector Store → LangChain → Response
```

### 3. Strategy Query Flow

```
Strategy Question → Strategy Engine → Business Context → TinyLlama → Response
```

## 🛠️ Technology Stack

### Backend

- **Python 3.11+**: Main programming language
- **Streamlit**: Web application framework
- **LangChain**: RAG implementation
- **ChromaDB**: Vector storage
- **Pandas**: Data processing

### AI/ML

- **TinyLlama**: Local LLM for strategy questions
- **Ollama**: LLM hosting and management
- **HuggingFace**: Embeddings model

### Deployment

- **Heroku**: Cloud hosting
- **ngrok**: Local Ollama tunneling
- **Streamlit Cloud**: Alternative deployment

## 🔧 Configuration

### Environment Variables

```bash
OLLAMA_URL=http://localhost:11434
STORE_DATA_PATH=./data/stores/
LOG_LEVEL=INFO
MAX_FILE_SIZE=10485760  # 10MB
```

### Store Configuration

```json
{
  "store_id": "store1",
  "name": "Main Store",
  "type": "retail",
  "categories": ["electronics", "clothing"],
  "settings": {
    "low_stock_threshold": 5,
    "profit_margin_target": 0.35
  }
}
```

## 📊 Performance Requirements

### Response Times

- Data queries: <5 seconds
- Strategy queries: <8 seconds
- File upload: <30 seconds

### Scalability

- Concurrent users: 1-5 initially
- File size limit: 10MB
- Store limit: 10 stores

## 🔒 Security Considerations

### Data Protection

- Store data isolation
- Input validation
- File type restrictions
- Size limits

### API Security

- Rate limiting
- Input sanitization
- Error handling
- Logging

## 🧪 Testing Strategy

### Unit Tests

- Individual module testing
- Mock external dependencies
- Edge case coverage

### Integration Tests

- End-to-end workflows
- API integration
- Database operations

### Performance Tests

- Response time validation
- Load testing
- Memory usage monitoring

## 📈 Monitoring & Logging

### Logging Levels

- **DEBUG**: Detailed debugging information
- **INFO**: General application flow
- **WARNING**: Potential issues
- **ERROR**: Error conditions
- **CRITICAL**: System failures

### Metrics

- Response times
- Error rates
- User activity
- System resources

## 🚀 Deployment Architecture

### Development

```
Local Machine → Streamlit → Ollama (Local)
```

### Production (Heroku)

```
Heroku App → ngrok Tunnel → Ollama (Local)
```

### Alternative (Streamlit Cloud)

```
Streamlit Cloud → External Ollama API
```

## 🔄 Development Workflow

### 1. Feature Development

1. Create feature branch
2. Implement module
3. Write tests
4. Update documentation
5. Create pull request

### 2. Testing

1. Run unit tests
2. Run integration tests
3. Manual testing
4. Performance testing

### 3. Deployment

1. Merge to main
2. Deploy to staging
3. User acceptance testing
4. Deploy to production

## 📚 API Documentation

### Question Classifier

```python
def classify_question(question: str) -> str:
    """
    Classify user question into data, strategy, or general.

    Args:
        question: User input question

    Returns:
        Classification: 'data_query', 'strategy_query', or 'general'
    """
```

### RAG Handler

```python
def process_data_query(question: str, store_id: str) -> str:
    """
    Process data-related questions using RAG.

    Args:
        question: User question
        store_id: Target store identifier

    Returns:
        Generated response based on store data
    """
```

### Strategy Engine

```python
def process_strategy_query(question: str, store_id: str) -> str:
    """
    Process strategy-related questions using TinyLlama.

    Args:
        question: User question
        store_id: Target store identifier

    Returns:
        Business strategy recommendation
    """
```

## 🔧 Maintenance

### Regular Tasks

- Update dependencies
- Monitor performance
- Review logs
- Backup data

### Updates

- Security patches
- Feature additions
- Performance improvements
- Bug fixes
