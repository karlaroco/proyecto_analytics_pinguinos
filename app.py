import pandas as pd
import plotly.express as px
import seaborn as sns
from dash import Dash, html, dcc, Input, Output, callback
import dash_ag_grid as dag

# 1. Carga y preparación de datos
df = sns.load_dataset('penguins').dropna()

# 2. Inicializar la App de Dash
app = Dash(__name__)

# Estilos reutilizables para el diseño de las tarjetas KPI
card_style = {
    'flex': '1',
    'padding': '20px',
    'borderRadius': '10px',
    'backgroundColor': 'white',
    'boxShadow': '2px 2px 10px rgba(0,0,0,0.1)',
    'textAlign': 'center',
    'borderTop': '5px solid #3498db'
}

# 3. Diseño del Layout (Estructura visual de la interfaz)
app.layout = html.Div(style={'fontFamily': 'Segoe UI, Arial', 'padding': '30px', 'backgroundColor': '#f4f7f6'}, children=[
    
    html.H1("🐧 Palmer Penguins Analytics Dashboard", style={'textAlign': 'center', 'marginBottom': '30px', 'color': '#2c3e50'}),
    
    # SECCIÓN DE FILTROS (Dropdown para seleccionar especies)
    html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '30px', 'justifyContent': 'center'}, children=[
        html.Div([
            html.Label("Filtrar por Especies:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='dropdown-especie',
                options=[{'label': i, 'value': i} for i in df['species'].unique()],
                value=list(df['species'].unique()), # Seleccionadas todas por defecto
                multi=True
            )
        ], style={'width': '400px'}),
    ]),

    # SECCIÓN DE KPIs (Tarjetas de Indicadores Clave)
    html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '30px'}, children=[
        html.Div([
            html.H3("Total Muestra", style={'fontSize': '1.2rem', 'margin': '0', 'color': '#7f8c8d'}),
            html.H2(id='kpi-total', style={'fontSize': '2.5rem', 'margin': '10px 0', 'color': '#2980b9'})
        ], style=card_style),
        
        html.Div([
            html.H3("Masa Promedio (g)", style={'fontSize': '1.2rem', 'margin': '0', 'color': '#7f8c8d'}),
            html.H2(id='kpi-masa', style={'fontSize': '2.5rem', 'margin': '10px 0', 'color': '#27ae60'})
        ], style=card_style),
        
        html.Div([
            html.H3("Largo Pico Promedio (mm)", style={'fontSize': '1.2rem', 'margin': '0', 'color': '#7f8c8d'}),
            html.H2(id='kpi-pico', style={'fontSize': '2.5rem', 'margin': '10px 0', 'color': '#e67e22'})
        ], style=card_style),
    ]),

    # SECCIÓN DE GRÁFICOS
    html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '30px'}, children=[
        html.Div([dcc.Graph(id='grafico-dispersion')], style={'flex': '1'}),
        html.Div([dcc.Graph(id='grafico-box')], style={'flex': '1'})
    ]),

    # SECCIÓN DE TABLA DE DATOS
    html.Div([
        html.H3("Explorador Detallado de Datos", style={'color': '#2c3e50'}),
        dag.AgGrid(
            id='tabla-datos',
            rowData=df.to_dict('records'),
            columnDefs=[{"field": i} for i in df.columns],
            dashGridOptions={"pagination": True, "paginationPageSize": 10},
            style={'height': '350px'}
        )
    ])
])

# 4. Callbacks (Lógica interactiva que une los filtros con los KPIs y Gráficos)
@callback(
    Output('kpi-total', 'children'),
    Output('kpi-masa', 'children'),
    Output('kpi-pico', 'children'),
    Output('grafico-dispersion', 'figure'),
    Output('grafico-box', 'figure'),
    Output('tabla-datos', 'rowData'),
    Input('dropdown-especie', 'value')
)
def update_dashboard(especies_seleccionadas):
    # Si el usuario deselecciona todo, evitamos que la app se rompa pasándole una lista vacía
    if not especies_seleccionadas:
        return "0", "0.0", "0.0", px.scatter(title="Sin datos"), px.box(title="Sin datos"), []
        
    # Filtrar el DataFrame original según la selección
    dff = df[df['species'].isin(especies_seleccionadas)]
    
    # 1. Cálculos de los KPIs dinámicos
    total = f"{len(dff)}"
    masa = f"{dff['body_mass_g'].mean():.1f}"
    pico = f"{dff['bill_length_mm'].mean():.1f}"
    
    # 2. Generación de Gráficos con Plotly Express
    fig_scat = px.scatter(
        dff, x="bill_length_mm", y="body_mass_g", 
        color="species", symbol="sex",
        title="Relación: Largo del Pico vs. Masa Corporal",
        labels={"bill_length_mm": "Largo del Pico (mm)", "body_mass_g": "Masa Corporal (g)"},
        template="plotly_white"
    )
    
    fig_box = px.box(
        dff, x="island", y="flipper_length_mm", 
        color="species",
        title="Distribución del Largo de la Aleta por Isla",
        labels={"island": "Isla", "flipper_length_mm": "Largo de Aleta (mm)"},
        template="plotly_white"
    )
    
    # 3. Retornar todas las actualizaciones en el orden de los Outputs del callback
    return total, masa, pico, fig_scat, fig_box, dff.to_dict('records')

# 5. Ejecución del servidor local (Configurado para ejecutarse localmente)
if __name__ == '__main__':
    app.run(debug=True, port=8050)