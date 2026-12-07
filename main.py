import pandas as pd
import plotly.express as px

from dash import Dash, html, dcc, Input, Output


# STEP 1: Load Dataset

url = "https://raw.githubusercontent.com/Coding-with-Adam/Dash-by-Plotly/master/Other/Monterrey/airbnb.csv"

df = pd.read_csv(url)

print("Dataset loaded successfully")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())


# STEP 2: Check Required Columns

required_columns = [
    'latitude',
    'longitude',
    'price',
    'minimum_nights'
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")


# STEP 3: Clean Dataset

df = df.dropna(subset=required_columns).copy()

df['price'] = pd.to_numeric(df['price'], errors='coerce')

df['minimum_nights'] = pd.to_numeric(
    df['minimum_nights'],
    errors='coerce'
)

df = df.dropna(
    subset=['price', 'minimum_nights']
)

if df.empty:
    raise ValueError("Dataset is empty after cleaning.")


# STEP 4: Create Dash Application

dash_app = Dash(__name__)

# Flask server for Vercel
server = dash_app.server

# Vercel entry point
app = server


# STEP 5: Create Layout

room_options = [
    {'label': 'All Rooms', 'value': 'All'}
]

if 'room_type' in df.columns:
    room_options += [
        {'label': str(room), 'value': room}
        for room in sorted(df['room_type'].dropna().unique())
    ]


max_price = max(10, int(df['price'].quantile(0.95)))

dash_app.layout = html.Div([

    html.H1(
        "Airbnb Data Analysis Dashboard",
        style={
            'textAlign': 'center',
            'color': '#2c3e50'
        }
    ),

    html.Hr(),

    # Summary Statistics

    html.Div([

        html.Div([
            html.H3("Total Listings"),
            html.H2(id='total-listings')
        ]),

        html.Div([
            html.H3("Average Price"),
            html.H2(id='average-price')
        ]),

        html.Div([
            html.H3("Average Minimum Nights"),
            html.H2(id='average-nights')
        ])

    ], style={
        'display': 'flex',
        'justifyContent': 'space-around',
        'textAlign': 'center',
        'flexWrap': 'wrap'
    }),

    html.Hr(),

    # Room Type Filter

    html.Label("Select Room Type"),

    dcc.Dropdown(
        id='room-filter',
        options=room_options,
        value='All',
        clearable=False
    ),

    html.Br(),

    # Price Filter

    html.Label("Select Maximum Price"),

    dcc.Slider(
        id='price-filter',
        min=0,
        max=max_price,
        step=10,
        value=max_price,
        marks=None,
        tooltip={
            "placement": "bottom",
            "always_visible": True
        }
    ),

    html.Br(),

    # Charts

    html.Div([

        dcc.Graph(
            id='price-chart',
            style={
                'width': '50%',
                'height': '400px'
            }
        ),

        dcc.Graph(
            id='room-chart',
            style={
                'width': '50%',
                'height': '400px'
            }
        )

    ], style={
        'display': 'flex',
        'width': '100%',
        'gap': '10px',
        'flexWrap': 'wrap'
    }),

    # Location Chart

    dcc.Graph(
        id='location-chart',
        style={
            'width': '100%',
            'height': '550px'
        }
    )

], style={
    'padding': '20px',
    'fontFamily': 'Arial'
})


# STEP 6: Create Callback

@dash_app.callback(

    Output('total-listings', 'children'),
    Output('average-price', 'children'),
    Output('average-nights', 'children'),

    Output('price-chart', 'figure'),
    Output('room-chart', 'figure'),
    Output('location-chart', 'figure'),

    Input('room-filter', 'value'),
    Input('price-filter', 'value')

)

def update_dashboard(selected_room, max_price):

    filtered_df = df[
        df['price'] <= max_price
    ].copy()

    if selected_room != 'All' and 'room_type' in df.columns:

        filtered_df = filtered_df[
            filtered_df['room_type'] == selected_room
        ]

    # Summary Statistics

    total = len(filtered_df)

    avg_price = (
        filtered_df['price'].mean()
        if total else 0
    )

    avg_nights = (
        filtered_df['minimum_nights'].mean()
        if total else 0
    )

    # Chart 1: Price Distribution

    price_fig = px.histogram(
        filtered_df,
        x='price',
        title='Airbnb Price Distribution',
        nbins=30
    )

    # Chart 2: Room Type Distribution

    if 'room_type' in filtered_df.columns:

        room_fig = px.pie(
            filtered_df,
            names='room_type',
            title='Listings by Room Type'
        )

    else:

        room_fig = px.scatter(
            title='Room type column unavailable'
        )

    # Chart 3: Geographic Distribution

    location_fig = px.scatter_map(
        filtered_df,
        lat='latitude',
        lon='longitude',
        color='price',
        hover_data=['minimum_nights'],
        zoom=10,
        title='Airbnb Listings Location',
        height=550,
        map_style="open-street-map"
    )

    return (

        f"{total:,}",

        f"${avg_price:,.2f}",

        f"{avg_nights:.1f}",

        price_fig,

        room_fig,

        location_fig

    )


# STEP 7: Local Execution

if __name__ == '__main__':

    dash_app.run(debug=True)