# Netflix Dashboard

An interactive dashboard for analyzing Netflix content data, built with Streamlit.

## Features

- 📊 Interactive visualizations
- 🔍 Advanced filtering and search capabilities
- 📝 Content analysis with word clouds and statistics
- 📈 Multiple chart types (bar, line, pie, heatmap)
- 🎨 Light/Dark theme toggle
- 📥 Data export functionality

## Installation

1. Clone this repository
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
2. Upload your Netflix dataset (CSV format)
3. Use the sidebar to:
   - Search for specific titles
   - Filter by type, country, year, actor, or genre
   - Choose different visualizations
   - Toggle between light and dark themes

## Data Format

The dashboard expects a CSV file with the following columns:
- show_id
- type
- title
- director
- cast
- country
- date_added
- release_year
- rating
- duration
- listed_in
- description
- duration_num
- duration_unit
- year_added
- month_added

## Features in Detail

### Visualizations
- Movies vs TV Shows distribution
- Top 10 Actors
- Top 10 Genres
- Content Added Over Time
- Top 10 Countries by Content
- Duration Distribution
- Rating Distribution
- Monthly Heatmap

### Content Analysis
- Word cloud of common words in descriptions
- Most frequent words analysis
- Duration distribution analysis
- Rating distribution analysis

### Data Export
- Download filtered data as CSV

## Contributing

Feel free to submit issues and enhancement requests! 