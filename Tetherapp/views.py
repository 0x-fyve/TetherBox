from django.shortcuts import render, redirect
import requests

# Create your views here.
api_key = "ac7fb93cf83b2dee1a843475270d9788"


def index(request):
    url = 'https://api.themoviedb.org/3/trending/all/week'
    params = {
            "api_key": api_key,
            "language": "en-US",
            "include_adult": "false",
            "include_video": "false",
            "page": "1"
        }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        trending = response.json().get('results', [])[:40]

        movie_genre_response = requests.get("https://api.themoviedb.org/3/genre/movie/list", params={"api_key": api_key})

        movie_genre_map = {}
        if response.status_code == 200:
            movie_genres = movie_genre_response.json().get("genres", [])

            movie_genre_map = {g["id"]: g["name"] for g in movie_genres}


        tv_genre_response = requests.get("https://api.themoviedb.org/3/genre/tv/list", params={"api_key": api_key})

        tv_genre_map = {}
        if response.status_code == 200:
            tv_genres = tv_genre_response.json().get("genres", [])

            tv_genre_map = {g["id"]: g["name"] for g in tv_genres}


        # Attach genre name to each movie
        for item in trending:
            genre_ids = item.get('genre_ids', [])
            media_type = item.get("media_type")

            if genre_ids:
                first_genre_id = genre_ids[0]

                if media_type == "movie":
                    item["genre"] = movie_genre_map.get(first_genre_id)

                elif media_type == "tv":
                    item["genre"] = tv_genre_map.get(first_genre_id)

                else:
                    item["genre"] = None
            else:
                item["genre"] = None

    return render(request, 'index.html', {'trending': trending})

def search_result(request):
    url = "https://api.themoviedb.org/3/search/multi"

    if request.method == 'GET':
        query = request.GET.get('query')
        all_results = []
        total_pages_to_fetch = 5

        for page_num in range(1, total_pages_to_fetch +1):

            params = {
            "api_key": api_key,
            "query": query,
            "page": page_num,
            "language": "en-US"
            }

            response = requests.get(url, params=params)

            if response.status_code == 200:
                all_results += response.json().get('results', [])

        results = [item for item in all_results 
            if item.get("media_type") in ["movie", "tv"]
            if item.get("poster_path")
            if item.get("popularity")
        ]


        results = sorted(results, 
            key=lambda x: x.get("popularity", 0), 
            reverse=True) #sort by popularity
        
        movie_genre_response = requests.get("https://api.themoviedb.org/3/genre/movie/list", params={"api_key": api_key})

        movie_genre_map = {}
        if response.status_code == 200:
            movie_genres = movie_genre_response.json().get("genres", [])

            movie_genre_map = {g["id"]: g["name"] for g in movie_genres}


        tv_genre_response = requests.get("https://api.themoviedb.org/3/genre/tv/list", params={"api_key": api_key})

        tv_genre_map = {}
        if response.status_code == 200:
            tv_genres = tv_genre_response.json().get("genres", [])

            tv_genre_map = {g["id"]: g["name"] for g in tv_genres}

        # Attach genre name to each movie
        for item in results:
            genre_ids = item.get('genre_ids', [])
            media_type = item.get("media_type")

            genres = []

            for gid in genre_ids:
                if media_type == "movie":
                    name = movie_genre_map.get(gid)
                elif media_type == "tv":
                    name = tv_genre_map.get(gid)
                else:
                    name = None

                if name:
                    genres.append(name)

    else: results = []
        
    return render(request, 'search.html', {'results':results, 'query':query})

def detail(request, id):
    url = f"https://api.themoviedb.org/3/movie/{id}"
    params = {
        "api_key": api_key,
        "language": "en-US",
        "append_to_response": "credits"
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        details = response.json()
        credits = response.json().get('credits', [])

        if credits:
            casts = credits.get("cast", [])[:8]

    recon_url = f"https://api.themoviedb.org/3/movie/{id}/recommendations"
    recommendation = []
    total_pages_to_fetch = 3

    for page_num in range(1, total_pages_to_fetch +1):
        recon_params = {
            "api_key": api_key,
            "language": "en-us",
            "page": page_num
        }

        recon_response = requests.get(recon_url, params=recon_params)
        if recon_response.status_code == 200:
            recommendation += recon_response.json().get('results', [])          

    context = {
        'details': details,
        'recommendation': recommendation,
        'casts': casts
    }

    return render(request, 'movie_detail.html', context)  

def tv_detail(request, id):
    url = f"https://api.themoviedb.org/3/tv/{id}"
    params = {
        "api_key": api_key,
        "language": "en-US",
        "append_to_response": "credits"
    }

    response = requests.get(url, params=params)
    if response.status_code == 200:
        details = response.json()
        credits = response.json().get('credits', [])
        created_by = response.json().get('created_by', [])
        networks = response.json().get('networks', [])
        latest_episode = response.json().get('last_episode_to_air', [])
        seasons = response.json().get('seasons', [])

        if credits:
            casts = credits.get('cast', [])[:8]


    recon_url = f"https://api.themoviedb.org/3/tv/{id}/recommendations"
    total_pages_to_fetch = 3
    recommendation = []

    for page_num in range(1, total_pages_to_fetch +1):
        recon_params = {
            "api_key": api_key,
             "language": "en-us",
             "page": page_num
        }

        recon_response = requests.get(recon_url, params=recon_params)
        if recon_response.status_code == 200:
            recommendation += recon_response.json().get('results', [])

    context = {
        "details": details,
        "casts" : casts,
        "recommendation": recommendation,
        "created_by": created_by,
        "networks": networks,
        "latest_episode": latest_episode,
        "seasons": seasons
    }        

    return render(request, 'tv_detail.html', context)      

def person(request, id):
    casts = []
    tv = []
    url = f"https://api.themoviedb.org/3/person/{id}"
    params = {
        "api_key": api_key,
        "language": "en-us",
        "append_to_response": "movie_credits,tv_credits"
    }

    response = requests.get(url, params=params)
    if response.status_code == 200:
        details = response.json()
        movie_credits = response.json().get('movie_credits')
        tv_credits = response.json().get('tv_credits')

        

        if movie_credits:
            castss = movie_credits.get('cast', [])

            known_for = sorted(castss, 
            key=lambda x: x.get("popularity", 0), 
            reverse=True) #sort by popularity

            known_for = known_for[:12]

            casts = sorted(castss, 
            key=lambda x: x.get("release_date", 0), 
            reverse=True)[:6] #sort by popularity


        if tv_credits:
            tvs = tv_credits.get('cast', [])

            tv = sorted(tvs, 
            key=lambda x: x.get("release_date", 0), 
            reverse=True)[:6] #sort by popularity

        count = len(castss) + len(tvs)    

           

    context = {
        "details": details,
        "casts": casts,
        "known_for": known_for,
        "tv": tv,
        "count": count
    }
    return render(request, 'person.html', context)