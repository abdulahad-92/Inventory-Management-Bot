# 🌟 Rising Stars Inventory Bot

A comprehensive inventory management system powered by AI, designed for the Dell Latitude 5320 with Ollama, LangChain, and Streamlit.

## 🚀 Features

- **Excel Integration**: Load and analyze inventory data from `inventory.xlsx`
- **AI-Powered Analysis**: Natural language queries using Mistral-7B via Ollama
- **Real-time Alerts**: Low stock and overdue restock notifications
- **Interactive Dashboard**: Beautiful Streamlit interface with dark theme
- **Sales Forecasting**: Predict next week's sales with 10% growth projection
- **PDF Reports**: Generate comprehensive inventory reports
- **Category Analytics**: Group and analyze data by product categories
- **Price Optimization**: Suggest 10% discounts for slow-moving items

## 📋 Requirements

### Hardware

- Dell Latitude 5320 (i5 11th Gen, 16GB RAM, 512GB SSD)
- Windows 10/11

### Software

- Python 3.10+
- Ollama (with Mistral-7B model)
- 2GB free disk space

## 🛠️ Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install and Setup Ollama

```bash
# Download Ollama from https://ollama.ai
# Install and start the service
ollama serve

# Pull the Mistral model
ollama pull mistral
```

### 3. Create Sample Data (Optional)

```bash
python scripts/create_enhanced_sample_data.py
```

## 🚀 Usage

### Quick Start

```bash
# Run the enhanced bot (recommended)
python run_app.py

# Or run directly
streamlit run src/inventory_bot_enhanced.py
```

### Test the Bot

```bash
# Run comprehensive tests
python tests/test_enhanced_bot.py
```

## 📊 Data Format

Your `inventory.xlsx` file should contain these columns:

| Column          | Type  | Description           |
| --------------- | ----- | --------------------- |
| Item_ID         | int   | Unique identifier     |
| Item_Name       | str   | Product name          |
| Category        | str   | Product category      |
| Quantity        | int   | Current stock level   |
| Price           | float | Unit price            |
| Last_Restock    | date  | Last restock date     |
| Last_Sale       | date  | Last sale date        |
| Sales_Last_Week | int   | Sales count this week |

## 🎯 Key Features Explained

### 1. Inventory Analysis

- **Low Stock Detection**: Items with quantity < 5
- **Top Sellers**: Top 2 items by weekly sales
- **Overdue Restocks**: Items not restocked in 30+ days
- **Price Suggestions**: 10% discount for items with < 3 weekly sales

### 2. AI Assistant

- Natural language queries about inventory
- Powered by Mistral-7B via Ollama
- Context-aware responses using Chroma vector store
- Conversation memory for follow-up questions

### 3. Visual Analytics

- Interactive sales charts
- Category performance pie charts
- Real-time metrics dashboard
- Sales forecasting visualization

### 4. Report Generation

- Comprehensive PDF reports
- Downloadable inventory summaries
- Professional formatting with Rising Stars branding

## 🔧 Configuration

### Ollama Settings

The bot uses these Ollama parameters:

- Model: `tinyllama` (optimized for 16GB RAM systems)
- Temperature: 0.1 (for consistent responses)
- Top-p: 0.9

**Note**: If you have more RAM available, you can change the model to `mistral` in the code for better responses.

### Vector Store

- Embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- Database: Chroma (local storage)
- Chunk size: 500 characters

## 🐛 Troubleshooting

### Common Issues

1. **"Ollama not running"**

   ```bash
   ollama serve
   ```

2. **"TinyLlama model not found"**

   ```bash
   ollama pull tinyllama
   ```

3. **"inventory.xlsx not found"**

   - Upload via the sidebar file uploader
   - Or place the file in the same directory as the script

4. **Slow performance**
   - CPU-based inference is slower than GPU
   - Consider using smaller models like `phi3`
   - Close other applications to free up RAM

### Performance Tips

- Use SSD storage for faster file operations
- Close unnecessary browser tabs
- Restart Ollama if responses are slow
- Use the test script to verify setup

## 📁 File Structure

```
Al Assistant/
├── src/
│   └── inventory_bot_enhanced.py    # Main enhanced application
├── data/
│   ├── inventory_realistic.xlsx     # Enhanced inventory data
│   ├── inventory_summary.txt        # Generated analysis summary
│   ├── enhanced_inventory_report.pdf # Generated reports
│   └── chroma_db/                   # Vector store database
├── tests/
│   ├── test_enhanced_bot.py         # Enhanced test script
│   └── test_enhanced_queries.py     # Query tests
├── scripts/
│   ├── create_enhanced_sample_data.py # Enhanced data generator
│   ├── create_simple_enhanced_data.py # Simple data generator
│   ├── requirement_verification.py   # Verification script
│   └── run_bot.bat                   # Windows launcher
├── docs/
│   ├── README.md                     # This file
│   ├── inventory_bot_enhancements_instructions.txt
│   └── entrepreneurial_validation_framework.md
├── archives/                         # Old/unused files
├── requirements.txt                  # Python dependencies
└── run_app.py                       # Main launcher script
```

## 🎨 Customization

### Branding

The app uses "Rising Stars" branding throughout. To customize:

1. Edit the main header in `inventory_bot.py`
2. Update the PDF report title
3. Modify the CSS styling

### Analysis Parameters

- Low stock threshold: Change `< 5` in `analyze_inventory()`
- Overdue restock days: Change `30` in the analysis
- Price reduction threshold: Change `< 3` for sales count
- Growth prediction: Change `1.1` multiplier

## 📈 Business Value

This bot can help store owners:

- Reduce stockouts with proactive alerts
- Optimize pricing for better sales
- Identify top-performing categories
- Make data-driven restocking decisions
- Generate professional reports for stakeholders

## 🤝 Support

For issues or questions:

1. Check the troubleshooting section
2. Run the test script to diagnose problems
3. Verify all dependencies are installed
4. Ensure Ollama is running properly

## 📄 License

This project is designed for educational and commercial use. Feel free to modify and distribute according to your needs.

---

**Built with ❤️ for Rising Stars Store Management**
