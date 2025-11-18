import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import ast

# Set page configuration
st.set_page_config(
    page_title="Music Track Analysis Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1DB954;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #1DB954;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<h1 class="main-header">🎵 Music Track Analysis Dashboard</h1>', unsafe_allow_html=True)
st.write("Explore insights from your music track dataset with interactive visualizations and analysis.")

# Sidebar for file upload and controls
st.sidebar.header("Upload & Controls")
uploaded_file = st.sidebar.file_uploader("Choose an Excel file", type=['xlsx'])

# Analysis parameters
st.sidebar.header("Analysis Parameters")
top_n = st.sidebar.slider("Number of top items to show", 5, 20, 10)
min_year = st.sidebar.slider("Minimum release year", 1950, 2025, 2000)

def load_and_process_data(uploaded_file):
    """Load and process the uploaded dataset"""
    if uploaded_file is not None:
        df = pd.read_excel(uploaded_file)
        
        # Data cleaning and preprocessing
        df['album_release_date'] = pd.to_datetime(df['album_release_date'], errors='coerce')
        df['release_year'] = df['album_release_date'].dt.year
        
        # Handle genre lists
        def safe_literal_eval(val):
            try:
                if isinstance(val, str) and val.startswith('['):
                    return ast.literal_eval(val)
                return val if isinstance(val, list) else []
            except:
                return []
        
        df['artist_genres'] = df['artist_genres'].apply(safe_literal_eval)
        df['track_duration_min'] = df['track_duration_ms'] / 60000
        
        return df
    else:
        return None

def create_genre_df(df):
    """Create genre analysis dataframe"""
    genre_list = []
    for idx, row in df.iterrows():
        for genre in row['artist_genres']:
            genre_list.append({
                'genre': genre,
                'artist_name': row['artist_name'],
                'track_popularity': row['track_popularity']
            })
    return pd.DataFrame(genre_list)

# Main app logic
if uploaded_file is not None:
    # Load data with progress
    with st.spinner('Loading and processing data...'):
        df = load_and_process_data(uploaded_file)
        genre_df = create_genre_df(df)
    
    if df is not None:
        # Overview section
        st.markdown('<h2 class="section-header">📊 Dataset Overview</h2>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Tracks", len(df))
        with col2:
            st.metric("Unique Artists", df['artist_name'].nunique())
        with col3:
            st.metric("Date Range", f"{int(df['release_year'].min())}-{int(df['release_year'].max())}")
        with col4:
            st.metric("Explicit Tracks", f"{(df['explicit'].sum() / len(df) * 100):.1f}%")
        
        # Show raw data option
        if st.checkbox("Show raw data"):
            st.dataframe(df.head(100))
        
        # Popularity Analysis
        st.markdown('<h2 class="section-header">🔥 Popularity Analysis</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(f"Top {top_n} Most Popular Tracks")
            top_tracks = df.nlargest(top_n, 'track_popularity')[['track_name', 'artist_name', 'track_popularity']]
            st.dataframe(top_tracks)
        
        with col2:
            st.subheader(f"Top {top_n} Most Popular Artists")
            top_artists = df.groupby('artist_name').agg({
                'artist_popularity': 'mean',
                'artist_followers': 'mean',
                'track_id': 'count'
            }).rename(columns={'track_id': 'track_count'}).nlargest(top_n, 'artist_popularity')
            st.dataframe(top_artists)
        
        # Genre Analysis
        st.markdown('<h2 class="section-header">🎸 Genre Analysis</h2>', unsafe_allow_html=True)
        
        if not genre_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(f"Top {top_n} Most Common Genres")
                top_genres = genre_df['genre'].value_counts().head(top_n)
                
                fig, ax = plt.subplots(figsize=(10, 6))
                top_genres.plot(kind='barh', ax=ax, color='skyblue')
                ax.set_title(f'Top {top_n} Most Common Genres')
                ax.set_xlabel('Count')
                st.pyplot(fig)
            
            with col2:
                st.subheader("Genre Popularity Statistics")
                genre_stats = genre_df.groupby('genre').agg({
                    'track_popularity': ['mean', 'count']
                }).round(2)
                genre_stats.columns = ['Average Popularity', 'Count']
                genre_stats = genre_stats.nlargest(top_n, 'Count')
                st.dataframe(genre_stats)
        
        # Temporal Analysis
        st.markdown('<h2 class="section-header">📅 Temporal Analysis</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Tracks Released Per Year")
            filtered_df = df[df['release_year'] >= min_year]
            yearly_counts = filtered_df['release_year'].value_counts().sort_index()
            
            fig, ax = plt.subplots(figsize=(12, 6))
            yearly_counts.plot(kind='line', ax=ax, marker='o', color='green')
            ax.set_title('Tracks Released Per Year')
            ax.set_xlabel('Year')
            ax.set_ylabel('Number of Tracks')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
        
        with col2:
            st.subheader("Popularity Trends Over Time")
            yearly_popularity = filtered_df.groupby('release_year')['track_popularity'].mean()
            
            fig, ax = plt.subplots(figsize=(12, 6))
            yearly_popularity.plot(kind='line', ax=ax, marker='s', color='orange')
            ax.set_title('Average Track Popularity Over Time')
            ax.set_xlabel('Year')
            ax.set_ylabel('Average Popularity')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
        
        # Album and Duration Analysis
        st.markdown('<h2 class="section-header">💿 Album & Duration Analysis</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Album Type Distribution")
            album_type_counts = df['album_type'].value_counts()
            
            fig, ax = plt.subplots(figsize=(8, 8))
            ax.pie(album_type_counts.values, labels=album_type_counts.index, autopct='%1.1f%%', 
                   startangle=90, colors=['#ff9999','#66b3ff','#99ff99','#ffcc99'])
            ax.set_title('Distribution of Album Types')
            st.pyplot(fig)
        
        with col2:
            st.subheader("Track Duration Distribution")
            
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.hist(df['track_duration_min'], bins=30, alpha=0.7, color='purple', edgecolor='black')
            ax.set_title('Distribution of Track Duration')
            ax.set_xlabel('Duration (minutes)')
            ax.set_ylabel('Frequency')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            
            st.metric("Average Duration", f"{df['track_duration_min'].mean():.2f} minutes")
            st.metric("Longest Track", f"{df['track_duration_min'].max():.2f} minutes")
        
        # Correlation Analysis
        st.markdown('<h2 class="section-header">📈 Correlation Analysis</h2>', unsafe_allow_html=True)
        
        numeric_cols = ['track_popularity', 'track_duration_ms', 'artist_popularity', 'artist_followers', 'album_total_tracks']
        correlation_matrix = df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
        ax.set_title('Correlation Matrix of Numerical Variables')
        st.pyplot(fig)
        
        # Explicit Content Analysis
        st.markdown('<h2 class="section-header">⚠️ Explicit Content Analysis</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            explicit_counts = df['explicit'].value_counts()
            labels = ['Non-Explicit', 'Explicit']
            
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.bar(labels, explicit_counts.values, color=['lightblue', 'lightcoral'])
            ax.set_title('Explicit vs Non-Explicit Tracks')
            ax.set_ylabel('Count')
            for i, v in enumerate(explicit_counts.values):
                ax.text(i, v + 0.5, str(v), ha='center', va='bottom')
            st.pyplot(fig)
        
        with col2:
            explicit_stats = df.groupby('explicit').agg({
                'track_popularity': 'mean',
                'track_id': 'count'
            }).rename(columns={'track_id': 'track_count'})
            st.dataframe(explicit_stats)
        
        # Artist Insights
        st.markdown('<h2 class="section-header">🎤 Artist Insights</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(f"Artists with Most Tracks")
            artist_track_counts = df['artist_name'].value_counts().head(top_n)
            st.dataframe(artist_track_counts.reset_index().rename(columns={'index': 'Artist', 'artist_name': 'Track Count'}))
        
        with col2:
            st.subheader("Artist Popularity vs Followers")
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.scatter(df['artist_popularity'], np.log10(df['artist_followers'] + 1), 
                      alpha=0.6, color='red')
            ax.set_title('Artist Popularity vs Followers (log scale)')
            ax.set_xlabel('Artist Popularity')
            ax.set_ylabel('Log10(Followers + 1)')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
        
        # Download processed data
        st.markdown('<h2 class="section-header">💾 Export Data</h2>', unsafe_allow_html=True)
        
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download processed data as CSV",
            data=csv,
            file_name="processed_music_data.csv",
            mime="text/csv"
        )
        
    else:
        st.error("Error loading the dataset. Please check the file format.")
else:
    # Welcome message when no file is uploaded
    st.info("👆 Please upload an Excel file to get started with the analysis.")
    
    # Sample data structure
    st.markdown("### Expected Data Format:")
    st.write("""
    Your Excel file should contain the following columns:
    - track_id, track_name, track_number, track_popularity, track_duration_ms
    - explicit, artist_name, artist_popularity, artist_followers, artist_genres
    - album_id, album_name, album_release_date, album_total_tracks, album_type
    """)
    
    # Create sample data for demonstration
    if st.checkbox("Show sample data structure"):
        sample_data = {
            'track_id': ['sample1', 'sample2'],
            'track_name': ['Sample Song 1', 'Sample Song 2'],
            'track_popularity': [75, 82],
            'track_duration_ms': [200000, 180000],
            'explicit': [False, True],
            'artist_name': ['Sample Artist 1', 'Sample Artist 2'],
            'artist_popularity': [80, 85],
            'artist_followers': [1000000, 2000000],
            'artist_genres': [['pop'], ['rock']],
            'album_name': ['Sample Album 1', 'Sample Album 2'],
            'album_release_date': ['2020-01-01', '2021-01-01'],
            'album_total_tracks': [12, 10],
            'album_type': ['album', 'single']
        }
        sample_df = pd.DataFrame(sample_data)
        st.dataframe(sample_df)

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit | Music Analysis Dashboard")
