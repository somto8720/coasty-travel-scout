import os
import burner_agent

os.environ["COASTY_API_KEY"] = "sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc"
burner_agent.API_KEY = os.environ["COASTY_API_KEY"]
burner_agent.HDRS["X-API-Key"] = burner_agent.API_KEY

burner_agent.generate_flight_recorder("560dfe1e-0f8f-41ec-b2a1-21192435e904")
