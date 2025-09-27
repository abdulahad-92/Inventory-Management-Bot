# 🚀 Development Guide

## 📋 Prerequisites

### Required Software

- **Python 3.11+**: [Download](https://python.org)
- **Git**: [Download](https://git-scm.com)
- **Ollama**: [Download](https://ollama.ai)
- **Cursor IDE**: [Download](https://cursor.sh)

### Required Python Packages

```bash
pip install -r requirements.txt
```

## 🏗️ Project Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd Al\ Assistant
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Ollama

```bash
# Install Ollama
ollama serve

# Pull TinyLlama model
ollama pull tinyllama

# Optional: Pull Mistral for better responses
ollama pull mistral
```

### 5. Create Sample Data

```bash
python scripts/create_enhanced_sample_data.py
```

### 6. Run Application

```bash
python run_app.py
# or
streamlit run src/main.py
```

## 🧪 Testing

### Run All Tests

```bash
python -m pytest tests/ -v
```

### Run Specific Test

```bash
python -m pytest tests/test_enhanced_bot.py -v
```

### Test Coverage

```bash
python -m pytest tests/ --cov=src --cov-report=html
```

## 🔧 Development Workflow

### 1. Feature Development

1. Create feature branch: `git checkout -b feature/feature-name`
2. Implement changes following coding standards
3. Write tests for new functionality
4. Update documentation if needed
5. Run tests: `python -m pytest tests/`
6. Format code: `black src/ tests/`
7. Lint code: `flake8 src/ tests/`
8. Commit changes: `git commit -m "feat: add feature description"`
9. Push branch: `git push origin feature/feature-name`
10. Create pull request

### 2. Code Standards

- Follow PEP 8 style guide
- Use type hints for all functions
- Write docstrings for public methods
- Keep functions under 50 lines
- Keep modules under 300 lines
- Use descriptive variable names

### 3. Testing Requirements

- Write unit tests for all new functions
- Test edge cases and error conditions
- Mock external dependencies
- Maintain >80% test coverage

## 📁 Module Development

### Creating New Modules

#### 1. Core Module Example

```python
# src/core/question_classifier.py
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class QuestionClassifier:
    """Classifies user questions into categories."""

    def __init__(self):
        self.data_keywords = ["stock", "inventory", "quantity", "price"]
        self.strategy_keywords = ["strategy", "profit", "marketing"]

    def classify(self, question: str) -> str:
        """
        Classify a question into data, strategy, or general.

        Args:
            question: User input question

        Returns:
            Classification result
        """
        # Implementation here
        pass
```

#### 2. Test Module Example

```python
# tests/test_question_classifier.py
import pytest
from src.core.question_classifier import QuestionClassifier

class TestQuestionClassifier:
    def test_data_question_classification(self):
        classifier = QuestionClassifier()
        result = classifier.classify("What's my stock level?")
        assert result == "data_query"

    def test_strategy_question_classification(self):
        classifier = QuestionClassifier()
        result = classifier.classify("How can I increase profits?")
        assert result == "strategy_query"
```

## 🐛 Debugging

### Common Issues

#### 1. Ollama Connection Error

```bash
# Check if Ollama is running
ollama list

# Start Ollama if not running
ollama serve
```

#### 2. Import Errors

```bash
# Ensure PYTHONPATH includes src directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

#### 3. File Not Found Errors

- Check file paths are correct
- Ensure data files exist in data/ directory
- Verify working directory

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Performance Optimization

### 1. Response Time Optimization

- Cache expensive operations
- Use async/await for I/O
- Implement connection pooling
- Optimize database queries

### 2. Memory Optimization

- Use generators for large datasets
- Clear unused variables
- Monitor memory usage
- Implement garbage collection

### 3. Code Optimization

- Profile code with cProfile
- Use appropriate data structures
- Avoid unnecessary computations
- Optimize imports

## 🔒 Security Considerations

### 1. Input Validation

- Validate all user inputs
- Sanitize file uploads
- Check file types and sizes
- Implement rate limiting

### 2. Data Protection

- Encrypt sensitive data
- Use secure file handling
- Implement access controls
- Log security events

### 3. API Security

- Validate API requests
- Implement authentication
- Use HTTPS in production
- Monitor for attacks

## 📚 Documentation

### 1. Code Documentation

- Write clear docstrings
- Use type hints
- Add inline comments for complex logic
- Document public APIs

### 2. User Documentation

- Update README.md
- Create user guides
- Document configuration options
- Provide troubleshooting guides

### 3. API Documentation

- Document all endpoints
- Provide examples
- Include error codes
- Update changelog

## 🚀 Deployment

### 1. Local Development

```bash
python run_app.py
```

### 2. Heroku Deployment

```bash
# Install Heroku CLI
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set OLLAMA_URL=your-ngrok-url

# Deploy
git push heroku main
```

### 3. Streamlit Cloud

1. Push code to GitHub
2. Connect to Streamlit Cloud
3. Configure environment variables
4. Deploy

## 🔧 Maintenance

### 1. Regular Tasks

- Update dependencies monthly
- Review and update documentation
- Monitor performance metrics
- Backup data regularly

### 2. Security Updates

- Update packages for security patches
- Review access controls
- Monitor logs for suspicious activity
- Test backup and recovery procedures

### 3. Performance Monitoring

- Monitor response times
- Track memory usage
- Check error rates
- Optimize slow queries

## 📞 Support

### Getting Help

1. Check documentation
2. Search existing issues
3. Create new issue with details
4. Contact development team

### Reporting Bugs

1. Describe the problem
2. Include steps to reproduce
3. Provide error messages
4. Include system information

### Feature Requests

1. Describe the feature
2. Explain the use case
3. Provide examples
4. Consider implementation effort
