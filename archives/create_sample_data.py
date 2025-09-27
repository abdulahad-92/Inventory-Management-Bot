"""
Script to create sample inventory.xlsx for testing the inventory bot
"""

import pandas as pd
from datetime import datetime, timedelta
import random

# Sample data
data = {
    'Item_ID': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    'Item_Name': [
        'Laptop Pro', 'Gaming Mouse', 'Wireless Headphones', 'Mechanical Keyboard',
        'T-Shirt Basic', 'Jeans Classic', 'Sneakers Sport', 'Hoodie Comfort',
        'Coffee Maker', 'Blender Pro', 'Toaster Deluxe', 'Microwave Compact',
        'Book Python Guide', 'Notebook Spiral', 'Pen Set Premium'
    ],
    'Category': [
        'Electronics', 'Electronics', 'Electronics', 'Electronics',
        'Clothing', 'Clothing', 'Clothing', 'Clothing',
        'Appliances', 'Appliances', 'Appliances', 'Appliances',
        'Office', 'Office', 'Office'
    ],
    'Quantity': [3, 15, 8, 12, 25, 18, 7, 10, 5, 9, 6, 4, 20, 30, 15],
    'Price': [1200.00, 45.99, 89.99, 125.00, 19.99, 59.99, 79.99, 49.99, 
              89.99, 129.99, 45.00, 199.99, 29.99, 4.99, 12.99],
    'Last_Restock': [
        datetime.now() - timedelta(days=45),  # Overdue
        datetime.now() - timedelta(days=10),
        datetime.now() - timedelta(days=5),
        datetime.now() - timedelta(days=20),
        datetime.now() - timedelta(days=50),  # Overdue
        datetime.now() - timedelta(days=15),
        datetime.now() - timedelta(days=3),
        datetime.now() - timedelta(days=25),
        datetime.now() - timedelta(days=40),  # Overdue
        datetime.now() - timedelta(days=8),
        datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=35),  # Overdue
        datetime.now() - timedelta(days=12),
        datetime.now() - timedelta(days=7),
        datetime.now() - timedelta(days=18)
    ],
    'Last_Sale': [
        datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=3),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=4),
        datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=3),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1)
    ],
    'Sales_Last_Week': [2, 8, 1, 5, 12, 7, 2, 4, 1, 3, 1, 1, 6, 15, 2]
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
df.to_excel('inventory.xlsx', index=False)
print("✅ Sample inventory.xlsx created successfully!")
print(f"📊 Created {len(df)} items across {df['Category'].nunique()} categories")
print(f"⚠️  {len(df[df['Quantity'] < 5])} items with low stock")
print(f"🔄 {len(df[df['Last_Restock'] < datetime.now() - timedelta(days=30)])} items with overdue restocks")
