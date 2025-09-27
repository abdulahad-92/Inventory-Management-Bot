"""
Script to create enhanced sample inventory_realistic.xlsx with all 18 columns
"""

import pandas as pd
from datetime import datetime, timedelta
import random

# Sample data with all 18 columns
data = {
    'Item_ID': list(range(1, 53)),
    'Item_Name': [
        'Laptop Dell XPS 13', 'Wireless Mouse Logitech', 'Smartphone iPhone 14', 'Bluetooth Headphones Sony',
        'USB-C Charging Cable', 'Power Bank Anker', '4K Smart TV 55"', 'Gaming Console PS5',
        'Wireless Keyboard', 'Tablet iPad Air', 'Smart Watch Apple', 'Laptop Stand Adjustable',
        'T-Shirt Basic Cotton', 'Jeans Classic Blue', 'Sneakers Running', 'Hoodie Comfort',
        'Summer Beach Dress', 'Winter Jacket Warm', 'Socks Pack 6', 'Baseball Cap',
        'Coffee Maker Deluxe', 'Blender Pro 1000W', 'Toaster 4-Slice', 'Microwave Compact',
        'Air Fryer Healthy', 'Rice Cooker Smart', 'Water Bottle Insulated', 'Lunch Box Steel',
        'Book Python Guide', 'Notebook Spiral 200pg', 'Pen Set Premium', 'Highlighter Pack',
        'Backpack School', 'Pencil Case Zipper', 'Calculator Scientific', 'Ruler Set Metal',
        'Cleaning Spray Multi', 'Trash Bags 30 Gallon', 'Paper Towels 12pk', 'Dish Soap Lemon',
        'Garden Gloves Leather', 'Plant Pot Ceramic', 'Seeds Tomato', 'Fertilizer Organic',
        'Halloween Pumpkin', 'Christmas Wreath', 'Holiday Cookbook', 'Party Decorations',
        'Tennis Racket Pro', 'Basketball Official', 'Soccer Ball FIFA', 'Running Shoes Nike',
        'Yoga Mat Premium', 'Dumbbells 10lb Set'
    ],
    'Category': [
        'Electronics', 'Electronics', 'Electronics', 'Electronics', 'Electronics', 'Electronics',
        'Electronics', 'Electronics', 'Electronics', 'Electronics', 'Electronics', 'Electronics',
        'Clothing', 'Clothing', 'Clothing', 'Clothing', 'Clothing', 'Clothing', 'Clothing', 'Clothing',
        'Appliances', 'Appliances', 'Appliances', 'Appliances', 'Appliances', 'Appliances', 'Appliances', 'Appliances',
        'Office', 'Office', 'Office', 'Office', 'Office', 'Office', 'Office', 'Office',
        'Home', 'Home', 'Home', 'Home', 'Garden', 'Garden', 'Garden', 'Garden',
        'Seasonal', 'Seasonal', 'Seasonal', 'Seasonal', 'Sports', 'Sports', 'Sports', 'Sports', 'Sports', 'Sports'
    ],
    'Quantity': [3, 12, 1, 7, 25, 8, 2, 4, 15, 6, 9, 5, 20, 18, 7, 10, 3, 5, 30, 15, 5, 9, 6, 4, 8, 7, 12, 6, 20, 30, 15, 25, 18, 22, 8, 12, 10, 25, 15, 8, 12, 6, 20, 8, 2, 3, 1, 4, 3, 5, 2, 1],
    'Price': [1299.99, 29.99, 999.99, 149.99, 12.99, 39.99, 799.99, 549.99, 49.99, 599.99, 399.99, 89.99,
             19.99, 59.99, 79.99, 49.99, 39.99, 89.99, 12.99, 24.99, 89.99, 129.99, 45.00, 199.99,
             159.99, 79.99, 24.99, 34.99, 29.99, 4.99, 12.99, 8.99, 49.99, 9.99, 19.99, 15.99,
             7.99, 15.99, 12.99, 4.99, 24.99, 19.99, 8.99, 14.99, 12.99, 29.99, 24.99, 15.99,
             89.99, 24.99, 19.99, 79.99, 29.99, 49.99],
    'Last_Restock': [
        datetime.now() - timedelta(days=45), datetime.now() - timedelta(days=10), datetime.now() - timedelta(days=50),
        datetime.now() - timedelta(days=5), datetime.now() - timedelta(days=15), datetime.now() - timedelta(days=8),
        datetime.now() - timedelta(days=40), datetime.now() - timedelta(days=3), datetime.now() - timedelta(days=12),
        datetime.now() - timedelta(days=7), datetime.now() - timedelta(days=20), datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=25), datetime.now() - timedelta(days=15), datetime.now() - timedelta(days=3),
        datetime.now() - timedelta(days=18), datetime.now() - timedelta(days=35), datetime.now() - timedelta(days=12),
        datetime.now() - timedelta(days=7), datetime.now() - timedelta(days=22), datetime.now() - timedelta(days=40),
        datetime.now() - timedelta(days=8), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=35),
        datetime.now() - timedelta(days=6), datetime.now() - timedelta(days=14), datetime.now() - timedelta(days=9),
        datetime.now() - timedelta(days=16), datetime.now() - timedelta(days=12), datetime.now() - timedelta(days=7),
        datetime.now() - timedelta(days=18), datetime.now() - timedelta(days=4), datetime.now() - timedelta(days=11),
        datetime.now() - timedelta(days=8), datetime.now() - timedelta(days=25), datetime.now() - timedelta(days=15),
        datetime.now() - timedelta(days=6), datetime.now() - timedelta(days=20), datetime.now() - timedelta(days=9),
        datetime.now() - timedelta(days=13), datetime.now() - timedelta(days=5), datetime.now() - timedelta(days=17),
        datetime.now() - timedelta(days=10), datetime.now() - timedelta(days=30), datetime.now() - timedelta(days=42),
        datetime.now() - timedelta(days=28), datetime.now() - timedelta(days=14), datetime.now() - timedelta(days=38),
        datetime.now() - timedelta(days=21), datetime.now() - timedelta(days=6), datetime.now() - timedelta(days=33),
        datetime.now() - timedelta(days=19), datetime.now() - timedelta(days=11)
    ],
    'Last_Sale': [
        datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=3), datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=3), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=4), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=2),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=3), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
        datetime.now() - timedelta(days=1), datetime.now() - timedelta(days=2)
    ],
    'Sales_Last_Week': [2, 8, 3, 5, 15, 6, 1, 4, 9, 2, 3, 1, 12, 7, 2, 4, 1, 3, 18, 6, 1, 3, 1, 1, 2, 1, 4, 2, 6, 15, 2, 5, 8, 3, 1, 4, 5, 12, 7, 2, 6, 1, 9, 3, 1, 2, 1, 1, 2, 1, 1, 1],
    'Supplier': [
        'TechSupply', 'TechSupply', 'ElectroMart', 'TechSupply', 'CableCo', 'TechSupply',
        'ElectroMart', 'GameWorld', 'TechSupply', 'ElectroMart', 'ElectroMart', 'TechSupply',
        'FashionCo', 'FashionCo', 'SportGear', 'FashionCo', 'FashionCo', 'FashionCo', 'FashionCo', 'FashionCo',
        'HomeAppliance', 'HomeAppliance', 'HomeAppliance', 'HomeAppliance', 'HomeAppliance', 'HomeAppliance', 'HomeAppliance', 'HomeAppliance',
        'OfficeSupply', 'OfficeSupply', 'OfficeSupply', 'OfficeSupply', 'OfficeSupply', 'OfficeSupply', 'OfficeSupply', 'OfficeSupply',
        'HomeGoods', 'HomeGoods', 'HomeGoods', 'HomeGoods', 'GardenCo', 'GardenCo', 'GardenCo', 'GardenCo',
        'SeasonalCo', 'SeasonalCo', 'SeasonalCo', 'SeasonalCo', 'SportGear', 'SportGear', 'SportGear', 'SportGear', 'SportGear', 'SportGear'
    ],
    'Seasonal': [False] * 52,
    'Promo_Price': [0] * 52,
    'Expiration_Date': [''] * 52,
    'Cost_Price': [909.99, 20.99, 699.99, 104.99, 9.09, 27.99, 559.99, 384.99, 34.99, 419.99, 279.99, 62.99,
                  13.99, 41.99, 55.99, 34.99, 27.99, 62.99, 9.09, 17.49, 62.99, 90.99, 31.50, 139.99,
                  111.99, 55.99, 17.49, 24.49, 20.99, 3.49, 9.09, 6.29, 34.99, 6.99, 13.99, 11.19,
                  5.59, 11.19, 9.09, 3.49, 17.49, 13.99, 6.29, 10.49, 9.09, 20.99, 17.49, 11.19,
                  62.99, 17.49, 13.99, 55.99, 20.99, 34.99],
    'Returns_Last_Month': [1, 0, 2, 3, 0, 1, 1, 0, 2, 1, 1, 0, 2, 1, 3, 1, 0, 2, 1, 0, 1, 0, 2, 1, 0, 1, 1, 0, 2, 1, 0, 1, 1, 0, 2, 1, 0, 1, 1, 0, 2, 1, 0, 1, 1, 0, 2, 1, 0, 1, 1, 0],
    'Customer_Type': [
        'Professional', 'General', 'Professional', 'Student', 'General', 'General', 'Professional', 'General',
        'General', 'Professional', 'Professional', 'General', 'Family', 'Family', 'Student', 'Student',
        'Family', 'Family', 'General', 'General', 'Family', 'Family', 'General', 'General', 'Family', 'Family',
        'General', 'General', 'Student', 'Student', 'General', 'General', 'Student', 'Student', 'General', 'General',
        'Family', 'Family', 'General', 'General', 'Family', 'Family', 'General', 'General', 'Family', 'Family',
        'General', 'General', 'Student', 'Student', 'General', 'General'
    ],
    'Shelf_Location': [
        'Electronics-Aisle1-Shelf3', 'Electronics-Aisle2-Shelf1', 'Electronics-Aisle1-Shelf1', 'Electronics-Aisle2-Shelf2',
        'Electronics-Aisle3-Shelf4', 'Electronics-Aisle2-Shelf3', 'Electronics-Aisle1-Shelf2', 'Electronics-Aisle3-Shelf1',
        'Electronics-Aisle2-Shelf4', 'Electronics-Aisle1-Shelf4', 'Electronics-Aisle3-Shelf2', 'Electronics-Aisle2-Shelf5',
        'Clothing-Aisle1-Shelf1', 'Clothing-Aisle1-Shelf2', 'Clothing-Aisle2-Shelf1', 'Clothing-Aisle2-Shelf2',
        'Clothing-Aisle1-Shelf3', 'Clothing-Aisle2-Shelf3', 'Clothing-Aisle3-Shelf1', 'Clothing-Aisle3-Shelf2',
        'Appliances-Aisle1-Shelf1', 'Appliances-Aisle1-Shelf2', 'Appliances-Aisle2-Shelf1', 'Appliances-Aisle2-Shelf2',
        'Appliances-Aisle1-Shelf3', 'Appliances-Aisle2-Shelf3', 'Appliances-Aisle3-Shelf1', 'Appliances-Aisle3-Shelf2',
        'Office-Aisle1-Shelf1', 'Office-Aisle1-Shelf2', 'Office-Aisle2-Shelf1', 'Office-Aisle2-Shelf2',
        'Office-Aisle1-Shelf3', 'Office-Aisle2-Shelf3', 'Office-Aisle3-Shelf1', 'Office-Aisle3-Shelf2',
        'Home-Aisle1-Shelf1', 'Home-Aisle1-Shelf2', 'Home-Aisle2-Shelf1', 'Home-Aisle2-Shelf2',
        'Garden-Aisle1-Shelf1', 'Garden-Aisle1-Shelf2', 'Garden-Aisle2-Shelf1', 'Garden-Aisle2-Shelf2',
        'Seasonal-Aisle1-Shelf1', 'Seasonal-Aisle1-Shelf2', 'Seasonal-Aisle2-Shelf1', 'Seasonal-Aisle2-Shelf2',
        'Sports-Aisle1-Shelf1', 'Sports-Aisle1-Shelf2', 'Sports-Aisle2-Shelf1', 'Sports-Aisle2-Shelf2'
    ],
    'Dimensions': [
        '14x10x1 inches', '5x3x2 inches', '6x3x0.5 inches', '8x6x3 inches', '4x1x0.5 inches', '6x4x2 inches',
        '48x28x4 inches', '15x4x4 inches', '18x6x1 inches', '10x7x0.5 inches', '4x4x1 inches', '12x8x2 inches',
        '12x8x2 inches', '16x12x2 inches', '12x8x4 inches', '20x16x2 inches', '14x10x1 inches', '24x18x3 inches',
        '8x6x1 inches', '10x8x2 inches', '12x10x8 inches', '8x6x12 inches', '14x10x6 inches', '18x12x10 inches',
        '12x10x8 inches', '10x8x6 inches', '10x3x3 inches', '8x6x4 inches', '9x6x1 inches', '8x5x0.5 inches',
        '6x4x1 inches', '7x5x1 inches', '18x12x6 inches', '8x6x2 inches', '12x8x1 inches', '10x6x1 inches',
        '8x6x2 inches', '12x8x4 inches', '10x8x2 inches', '6x4x1 inches', '10x8x1 inches', '8x6x6 inches',
        '4x4x1 inches', '6x4x2 inches', '8x6x4 inches', '12x8x2 inches', '6x4x1 inches', '10x8x3 inches',
        '28x11x2 inches', '9x9x9 inches', '8x8x8 inches', '12x8x4 inches', '24x6x0.5 inches', '12x8x2 inches'
    ],
    'Min_Stock_Level': [5, 10, 3, 5, 20, 8, 2, 4, 15, 6, 9, 5, 20, 18, 7, 10, 3, 5, 30, 15, 5, 9, 6, 4, 8, 7, 12, 6, 20, 30, 15, 25, 18, 22, 8, 12, 10, 25, 15, 8, 12, 6, 20, 8, 2, 3, 1, 4, 3, 5, 2, 1]
}

# Create DataFrame
df = pd.DataFrame(data)

# Add some expiration dates for testing
df.loc[df['Item_Name'] == 'Cleaning Spray Multi', 'Expiration_Date'] = '2025-09-25'  # Expiring in 7 days
df.loc[df['Item_Name'] == 'Trash Bags 30 Gallon', 'Expiration_Date'] = '2025-10-15'  # Expiring in 30 days
df.loc[df['Item_Name'] == 'Paper Towels 12pk', 'Expiration_Date'] = '2025-10-10'  # Expiring in 30 days

# Add some high return items for testing
df.loc[df['Item_Name'] == 'Bluetooth Headphones Sony', 'Returns_Last_Month'] = 7
df.loc[df['Item_Name'] == 'Sneakers Running', 'Returns_Last_Month'] = 8
df.loc[df['Item_Name'] == 'Coffee Maker Deluxe', 'Returns_Last_Month'] = 6

# Add some large items for testing
df.loc[df['Item_Name'] == '4K Smart TV 55"', 'Dimensions'] = '48x28x4 inches'  # 5376 cubic inches
df.loc[df['Item_Name'] == 'Air Fryer Healthy', 'Dimensions'] = '15x12x10 inches'  # 1800 cubic inches

# Save to Excel
df.to_excel('../data/inventory_realistic.xlsx', index=False)
print("✅ Enhanced inventory_realistic.xlsx created successfully!")
print(f"📊 Created {len(df)} items across {df['Category'].nunique()} categories")
print(f"⚠️  {len(df[df['Quantity'] < df['Min_Stock_Level']])} items with custom stock alerts")
print(f"💰 {len(df[((df['Price'] - df['Cost_Price']) / df['Price'] * 100) < 20])} items with low profit margins")
print(f"🔍 {len(df[df['Returns_Last_Month'] > 5])} items with quality alerts")
print(f"⏰ {len(df[df['Expiration_Date'] != ''])} items with expiration dates")
print(f"📦 {len(df[df['Dimensions'].str.contains('48x28x4|15x12x10')])} large items detected")
