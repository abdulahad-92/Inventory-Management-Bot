"""
Simple script to create enhanced inventory_realistic.xlsx with all 18 columns
"""

import pandas as pd
from datetime import datetime, timedelta
import random

# Create a simple enhanced dataset
data = []

# Sample items with all 18 columns
items = [
    ('Laptop Dell XPS 13', 'Electronics', 3, 1299.99, 'TechSupply', 'Professional', 'Electronics-Aisle1-Shelf3', '14x10x1 inches', 5),
    ('Wireless Mouse Logitech', 'Electronics', 12, 29.99, 'TechSupply', 'General', 'Electronics-Aisle2-Shelf1', '5x3x2 inches', 10),
    ('Smartphone iPhone 14', 'Electronics', 1, 999.99, 'ElectroMart', 'Professional', 'Electronics-Aisle1-Shelf1', '6x3x0.5 inches', 3),
    ('Bluetooth Headphones Sony', 'Electronics', 7, 149.99, 'TechSupply', 'Student', 'Electronics-Aisle2-Shelf2', '8x6x3 inches', 5),
    ('USB-C Charging Cable', 'Electronics', 25, 12.99, 'CableCo', 'General', 'Electronics-Aisle3-Shelf4', '4x1x0.5 inches', 20),
    ('Power Bank Anker', 'Electronics', 8, 39.99, 'TechSupply', 'General', 'Electronics-Aisle2-Shelf3', '6x4x2 inches', 8),
    ('4K Smart TV 55"', 'Electronics', 2, 799.99, 'ElectroMart', 'Professional', 'Electronics-Aisle1-Shelf2', '48x28x4 inches', 2),
    ('Gaming Console PS5', 'Electronics', 4, 549.99, 'GameWorld', 'General', 'Electronics-Aisle3-Shelf1', '15x4x4 inches', 4),
    ('T-Shirt Basic Cotton', 'Clothing', 20, 19.99, 'FashionCo', 'Family', 'Clothing-Aisle1-Shelf1', '12x8x2 inches', 20),
    ('Jeans Classic Blue', 'Clothing', 18, 59.99, 'FashionCo', 'Family', 'Clothing-Aisle1-Shelf2', '16x12x2 inches', 18),
    ('Sneakers Running', 'Clothing', 7, 79.99, 'SportGear', 'Student', 'Clothing-Aisle2-Shelf1', '12x8x4 inches', 7),
    ('Hoodie Comfort', 'Clothing', 10, 49.99, 'FashionCo', 'Student', 'Clothing-Aisle2-Shelf2', '20x16x2 inches', 10),
    ('Coffee Maker Deluxe', 'Appliances', 5, 89.99, 'HomeAppliance', 'Family', 'Appliances-Aisle1-Shelf1', '12x10x8 inches', 5),
    ('Blender Pro 1000W', 'Appliances', 9, 129.99, 'HomeAppliance', 'Family', 'Appliances-Aisle1-Shelf2', '8x6x12 inches', 9),
    ('Toaster 4-Slice', 'Appliances', 6, 45.00, 'HomeAppliance', 'General', 'Appliances-Aisle2-Shelf1', '14x10x6 inches', 6),
    ('Microwave Compact', 'Appliances', 4, 199.99, 'HomeAppliance', 'General', 'Appliances-Aisle2-Shelf2', '18x12x10 inches', 4),
    ('Book Python Guide', 'Office', 20, 29.99, 'OfficeSupply', 'Student', 'Office-Aisle1-Shelf1', '9x6x1 inches', 20),
    ('Notebook Spiral 200pg', 'Office', 30, 4.99, 'OfficeSupply', 'Student', 'Office-Aisle1-Shelf2', '8x5x0.5 inches', 30),
    ('Pen Set Premium', 'Office', 15, 12.99, 'OfficeSupply', 'General', 'Office-Aisle2-Shelf1', '6x4x1 inches', 15),
    ('Backpack School', 'Office', 18, 49.99, 'OfficeSupply', 'Student', 'Office-Aisle1-Shelf3', '18x12x6 inches', 18),
    ('Cleaning Spray Multi', 'Home', 10, 7.99, 'HomeGoods', 'Family', 'Home-Aisle1-Shelf1', '8x6x2 inches', 10),
    ('Trash Bags 30 Gallon', 'Home', 25, 15.99, 'HomeGoods', 'Family', 'Home-Aisle1-Shelf2', '12x8x4 inches', 25),
    ('Paper Towels 12pk', 'Home', 15, 12.99, 'HomeGoods', 'General', 'Home-Aisle2-Shelf1', '10x8x2 inches', 15),
    ('Dish Soap Lemon', 'Home', 8, 4.99, 'HomeGoods', 'General', 'Home-Aisle2-Shelf2', '6x4x1 inches', 8),
    ('Garden Gloves Leather', 'Garden', 12, 24.99, 'GardenCo', 'Family', 'Garden-Aisle1-Shelf1', '10x8x1 inches', 12),
    ('Plant Pot Ceramic', 'Garden', 6, 19.99, 'GardenCo', 'Family', 'Garden-Aisle1-Shelf2', '8x6x6 inches', 6),
    ('Seeds Tomato', 'Garden', 20, 8.99, 'GardenCo', 'General', 'Garden-Aisle2-Shelf1', '4x4x1 inches', 20),
    ('Fertilizer Organic', 'Garden', 8, 14.99, 'GardenCo', 'General', 'Garden-Aisle2-Shelf2', '6x4x2 inches', 8),
    ('Halloween Pumpkin', 'Seasonal', 2, 12.99, 'SeasonalCo', 'Family', 'Seasonal-Aisle1-Shelf1', '8x6x4 inches', 2),
    ('Christmas Wreath', 'Seasonal', 3, 29.99, 'SeasonalCo', 'Family', 'Seasonal-Aisle1-Shelf2', '12x8x2 inches', 3),
    ('Holiday Cookbook', 'Seasonal', 1, 24.99, 'SeasonalCo', 'General', 'Seasonal-Aisle2-Shelf1', '6x4x1 inches', 1),
    ('Party Decorations', 'Seasonal', 4, 15.99, 'SeasonalCo', 'General', 'Seasonal-Aisle2-Shelf2', '10x8x3 inches', 4),
    ('Tennis Racket Pro', 'Sports', 3, 89.99, 'SportGear', 'Student', 'Sports-Aisle1-Shelf1', '28x11x2 inches', 3),
    ('Basketball Official', 'Sports', 5, 24.99, 'SportGear', 'Student', 'Sports-Aisle1-Shelf2', '9x9x9 inches', 5),
    ('Soccer Ball FIFA', 'Sports', 2, 19.99, 'SportGear', 'General', 'Sports-Aisle2-Shelf1', '8x8x8 inches', 2),
    ('Running Shoes Nike', 'Sports', 1, 79.99, 'SportGear', 'General', 'Sports-Aisle2-Shelf2', '12x8x4 inches', 1),
    ('Yoga Mat Premium', 'Sports', 3, 29.99, 'SportGear', 'General', 'Sports-Aisle1-Shelf3', '24x6x0.5 inches', 3),
    ('Dumbbells 10lb Set', 'Sports', 5, 49.99, 'SportGear', 'General', 'Sports-Aisle1-Shelf4', '12x8x2 inches', 5)
]

# Create data for each item
for i, (name, category, quantity, price, supplier, customer_type, shelf_location, dimensions, min_stock) in enumerate(items, 1):
    # Calculate cost price (70% of selling price)
    cost_price = price * 0.7
    
    # Random sales last week (0-20)
    sales_last_week = random.randint(0, 20)
    
    # Random returns last month (0-10, with 5% chance of high returns)
    returns_last_month = random.randint(0, 10) if random.random() > 0.05 else random.randint(6, 10)
    
    # Random dates
    last_restock = datetime.now() - timedelta(days=random.randint(1, 60))
    last_sale = datetime.now() - timedelta(days=random.randint(1, 7))
    
    # Expiration date (only for some items)
    expiration_date = ''
    if random.random() < 0.1:  # 10% chance of having expiration
        if random.random() < 0.5:
            expiration_date = (datetime.now() + timedelta(days=random.randint(1, 7))).strftime('%Y-%m-%d')  # Urgent
        else:
            expiration_date = (datetime.now() + timedelta(days=random.randint(8, 30))).strftime('%Y-%m-%d')  # Soon
    
    data.append({
        'Item_ID': i,
        'Item_Name': name,
        'Category': category,
        'Quantity': quantity,
        'Price': price,
        'Last_Restock': last_restock.strftime('%Y-%m-%d'),
        'Last_Sale': last_sale.strftime('%Y-%m-%d'),
        'Sales_Last_Week': sales_last_week,
        'Supplier': supplier,
        'Seasonal': False,
        'Promo_Price': 0,
        'Expiration_Date': expiration_date,
        'Cost_Price': round(cost_price, 2),
        'Returns_Last_Month': returns_last_month,
        'Customer_Type': customer_type,
        'Shelf_Location': shelf_location,
        'Dimensions': dimensions,
        'Min_Stock_Level': min_stock
    })

# Create DataFrame
df = pd.DataFrame(data)

# Add some specific test cases
df.loc[df['Item_Name'] == 'Cleaning Spray Multi', 'Expiration_Date'] = '2025-09-25'  # Expiring in 7 days
df.loc[df['Item_Name'] == 'Trash Bags 30 Gallon', 'Expiration_Date'] = '2025-10-15'  # Expiring in 30 days
df.loc[df['Item_Name'] == 'Bluetooth Headphones Sony', 'Returns_Last_Month'] = 7  # High returns
df.loc[df['Item_Name'] == 'Sneakers Running', 'Returns_Last_Month'] = 8  # High returns

# Save to Excel
df.to_excel('../data/inventory_realistic.xlsx', index=False)
print("✅ Enhanced inventory_realistic.xlsx created successfully!")
print(f"📊 Created {len(df)} items across {df['Category'].nunique()} categories")
print(f"⚠️  {len(df[df['Quantity'] < df['Min_Stock_Level']])} items with custom stock alerts")
print(f"💰 {len(df[((df['Price'] - df['Cost_Price']) / df['Price'] * 100) < 20])} items with low profit margins")
print(f"🔍 {len(df[df['Returns_Last_Month'] > 5])} items with quality alerts")
print(f"⏰ {len(df[df['Expiration_Date'] != ''])} items with expiration dates")
print(f"📦 {len(df[df['Dimensions'].str.contains('48x28x4|28x11x2')])} large items detected")
