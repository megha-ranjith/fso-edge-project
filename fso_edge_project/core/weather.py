def apply_weather_to_graph(G, weather_mode: str):
    if weather_mode == "clear":
        distance_limit = 1300
        factor = 1.0
    elif weather_mode == "light_fog":
        distance_limit = 950
        factor = 0.65
    else:
        distance_limit = 600
        factor = 0.35

    for u, v, data in G.edges(data=True):
        dist = data["distance"]
        base = data["base_capacity"]

        if dist > distance_limit:
            data["capacity"] = 0.0
            data["active"] = False
        else:
            data["capacity"] = round(base * factor, 2)
            data["active"] = data["capacity"] > 0