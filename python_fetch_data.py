import requests

# 1. SETUP
# We need the ID of the movie we want to test (The Batman = 414906)
MOVIE_ID = 414906
API_KEY = "YOUR_API_KEY_HERE" # OR use the Token method below
ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJhYzdmYjkzY2Y4M2IyZGVlMWE4NDM0NzUyNzBkOTc4OCIsIm5iZiI6MTc2NTM4MDI3OC4zNzUsInN1YiI6IjY5Mzk5MGI2YmNiYzZhNDc4YjYzOGEzMiIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.2gN2pyrKGRCn2UcfjJJgkNGFAxp5-t_BpAJy0DeyTc4"

def get_full_movie_details():
    # 2. THE URL
    # Notice the 'append_to_response' parameter. 
    # This is the "Combo Meal" command.
    url = f"https://api.themoviedb.org/3/movie/{MOVIE_ID}"
    
    params = {
        "append_to_response": "credits,recommendations,release_dates",
        "language": "en-US"
    }

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    print(f"Fetching data for Movie ID: {MOVIE_ID}...")
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code != 200:
        print("Error:", response.status_code)
        return

    data = response.json()

    # ---------------------------------------------------------
    # TEACHING MOMENT 1: Basic Details
    # These are sitting right at the top level of the JSON.
    # ---------------------------------------------------------
    title = data.get('title')
    runtime = data.get('runtime') # Returns minutes (e.g., 176)
    
    # Simple math to make it readable
    hours = runtime // 60
    minutes = runtime % 60
    formatted_runtime = f"{hours}h {minutes}m"

    print(f"\n--- BASIC INFO ---")
    print(f"Title: {title}")
    print(f"Runtime: {formatted_runtime}")

    # ---------------------------------------------------------
    # TEACHING MOMENT 2: The Cast (Nested Data)
    # The cast is inside the 'credits' dictionary we requested.
    # ---------------------------------------------------------
    cast_list = data.get('credits', {}).get('cast', [])
    
    print(f"\n--- TOP CAST (First 5) ---")
    # We slice [:5] because there might be 100 people in the cast
    for actor in cast_list[:5]:
        name = actor.get('name')
        character = actor.get('character')
        print(f"{name} as {character}")

    # ---------------------------------------------------------
    # TEACHING MOMENT 3: The Age Rating (The Tricky Logic)
    # 'release_dates' contains a list of countries. We need to find 'US'.
    # ---------------------------------------------------------
    rating = "Not Rated"
    
    # Get the list of all country releases
    all_releases = data.get('release_dates', {}).get('results', [])
    
    # Loop through countries to find 'US'
    for country in all_releases:
        if country['iso_3166_1'] == 'US':
            # The US might have multiple release types (Premiere, Digital, Theatrical).
            # We usually grab the first one that has a certification.
            for release in country['release_dates']:
                if release['certification']:
                    rating = release['certification']
                    break # Stop looking once we found it
    
    print(f"\n--- CERTIFICATION ---")
    print(f"Rating: {rating}")

    # ---------------------------------------------------------
    # TEACHING MOMENT 4: Recommendations
    # ---------------------------------------------------------
    recs = data.get('recommendations', {}).get('results', [])
    
    print(f"\n--- RECOMMENDATIONS ---")
    for movie in recs[:3]:
        print(f"Recommended: {movie['title']} ({movie['vote_average']}/10)")

# Run the function
if __name__ == "__main__":
    get_full_movie_details()