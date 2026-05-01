import dash
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px
import numpy as np

# إعداد التطبيق
app = dash.Dash(__name__)
server = app.server  # هذا السطر ضروري جداً لـ Render

# --- ملاحظة: استبدل هذا الجزء ببياناتك الحقيقية ---
# لو كان عندك ملف CSV استخدم: df = pd.read_csv('filename.csv')
np.random.seed(42)
dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
locations = ['Downtown', 'Westside', 'Eastside']
items = ['Latte', 'Cappuccino', 'Croissant', 'Espresso', 'Muffin', 'Tea']
df = pd.DataFrame({
    'Transaction Date': np.random.choice(dates, 500),
    'Location': np.random.choice(locations, 500),
    'Item': np.random.choice(items, 500),
    'Total Spent': np.random.uniform(5, 50, 500),
    'Payment Method': np.random.choice(['Cash', 'Credit Card', 'Mobile Pay'], 500)
})
df['Transaction Date'] = pd.to_datetime(df['Transaction Date'])

# تصميم الواجهة
app.layout = html.Div(style={'fontFamily': 'Segoe UI, sans-serif', 'backgroundColor': '#f9f9f9', 'padding': '20px'}, children=[
    html.H1("Cafe Sales Analytics Dashboard", style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '30px'}),
    
    html.Div([
        html.Label("Filter by Location:", style={'fontWeight': 'bold', 'marginRight': '10px'}),
        dcc.Dropdown(
            id='location-filter',
            options=[{'label': loc, 'value': loc} for loc in df['Location'].unique()],
            value=df['Location'].unique()[0],
            clearable=False,
            style={'width': '300px'}
        ),
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),

    html.Div([
        dcc.Graph(id='time-series-chart')
    ], style={'backgroundColor': 'white', 'padding': '15px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),

    html.Div([
        html.Div([
            dcc.Graph(id='item-sales-chart')
        ], style={'width': '58%', 'display': 'inline-block', 'backgroundColor': 'white', 'padding': '15px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
        
        html.Div([
            dcc.Graph(id='payment-method-chart') 
        ], style={'width': '38%', 'display': 'inline-block', 'float': 'right', 'backgroundColor': 'white', 'padding': '15px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
    ])
])

@app.callback(
    [Output('time-series-chart', 'figure'),
     Output('item-sales-chart', 'figure'),
     Output('payment-method-chart', 'figure')],
    [Input('location-filter', 'value')]
)
def update_graphs(selected_location):
    filtered_df = df[df['Location'] == selected_location].copy()
    
    # 1. الرسم الأول: مبيعات أسبوعية
    weekly_sales = filtered_df.resample('W', on='Transaction Date')['Total Spent'].sum().reset_index()
    fig1 = px.line(weekly_sales, x='Transaction Date', y='Total Spent', 
                  title=f'Weekly Revenue Trend: {selected_location}',
                  line_shape='spline', markers=True, color_discrete_sequence=['#2E86C1'])

    # 2. الرسم الثاني: أفضل الأصناف
    top_items = filtered_df.groupby('Item')['Total Spent'].sum().nlargest(10).reset_index()
    fig2 = px.bar(top_items, x='Total Spent', y='Item', orientation='h',
                  title=f'Top Selling Items in {selected_location}',
                  color='Total Spent', color_continuous_scale='Blues')

    # 3. الرسم الثالث: طرق الدفع
    payment_data = filtered_df['Payment Method'].value_counts().reset_index()
    payment_data.columns = ['Method', 'Count']
    fig3 = px.pie(payment_data, values='Count', names='Method', hole=0.5,
                  title='Payment Methods Distribution')

    return fig1, fig2, fig3

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8050)