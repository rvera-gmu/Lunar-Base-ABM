# -*- coding: utf-8 -*-
"""
Lunar Base ABM - Run Code (with visual)

Description: Visual output of Lunar Base ABM. User inputs include number of
astronauts, nubmer of rovers, and frames per second. Grid square is in units of
square kilometers. Output charts include:
1. Base vs Gateway Tension Levels
2. Base vs Gateway Coping Capacity
3. Base Science, Assembly, Maintenance, and Troubleshooting task completions
4. Gateway Science, Assembly, Maintenance, and Troubleshooting task completions 
5. Base Resource Levels (food, water, air, waste)
6. Gateway Resource Levels (food, water, air, waste)
7. Base Exploration and Infrastructure task completion
8. Base vs Gateway Equipment Consumables and Durables
9. Synthetic TLX SCore
10. Technology Level
11. Base vs Gateway Energy Levels

 
Last Updated: 11/13/2025
"""


from mesa.visualization.modules import CanvasGrid
from mesa.visualization import ChartModule
from mesa.visualization.ModularVisualization import ModularServer
from mesa.visualization.UserParam import Slider
from Lunar_Base_ABM import Moon
import socket


astronaut_color = "red"
rover_color = "black"
base_color = "gray"
gateway_color = "gray"
food_color = "green"
water_color = "blue"
air_color = "orange"
infrastructure_color = "purple"
waste_color = "brown"
exploration_color = "green"
science_color = "blue"
assembly_color = "purple"
maintenance_color = "orange"
troubleshooting_color = "red"
base_equipment_consumables_color = "red"
base_equipment_durables_color = "orange"
gateway_equipment_consumables_color = "blue"
gateway_equipment_durables_color = "purple"



def agent_portrayal(agent):
    if agent is None:
        return
    portrayal = {}
    
    if agent.type == "Astronaut":
        portrayal = {"Shape": "circle",
                 "Filled": "true",
                 "Layer": 3,
                 "Color": astronaut_color,
                 "r": 0.5}
                 
                 
    elif agent.type == "Rover":
       portrayal = {"Shape": "circle",
                 "Filled": "true",
                 "Layer": 2,
                 "Color": rover_color,
                 "r": 0.5}
                 
    elif agent.type == "Moon_Base":
        portrayal = {"Shape": "rect",
                 "Filled": "true",
                 "Layer": 1,
                 "Color": base_color,
                 "w": 1,
                 "h":0.9}

        
    elif agent.type == "Gateway":
        portrayal = {"Shape": "rect",
                 "Filled": "true",
                 "Layer": 1,
                 "Color": gateway_color,
                 "w": 1,
                 "h":0.9}

      
    return portrayal


grid = CanvasGrid(agent_portrayal, 50, 50, 500, 500)



tension_chart = ChartModule(
    [
        {"Label": "Base_Tension", "Color": science_color},
        {"Label": "Gateway_Tension", "Color": exploration_color}
        
    ],
    data_collector_name="datacollector"
)

coping_capacity_chart = ChartModule(
    [
        {"Label": "Base_Coping_Capacity", "Color": science_color},
        {"Label": "Gateway_Coping_Capacity", "Color": exploration_color}
        
    ],
    data_collector_name="datacollector"
)




resource_chart_1 = ChartModule(
    [
        {"Label": "Base_Food", "Color": food_color},
        {"Label": "Base_Water", "Color": water_color},
        {"Label": "Base_Air", "Color": air_color},
        {"Label": "Base_Waste", "Color": waste_color}
        
    ],
    data_collector_name="datacollector"
)

activity_chart_1 = ChartModule(
    [
        {"Label": "Base_Science", "Color": science_color},
        {"Label": "Base_Assembly", "Color": assembly_color},
        {"Label": "Base_Maintenance", "Color": maintenance_color},
        {"Label": "Base_Troubleshooting", "Color": troubleshooting_color}

        
    ],
    data_collector_name="datacollector"
)


activity_chart_2 = ChartModule(
    [
        {"Label": "Gateway_Science", "Color": science_color},
        {"Label": "Gateway_Assembly", "Color": assembly_color},
        {"Label": "Gateway_Maintenance", "Color": maintenance_color},
        {"Label": "Gateway_Troubleshooting", "Color": troubleshooting_color}

        
    ],
    data_collector_name="datacollector"
)



resource_chart_2 = ChartModule(
    [
        {"Label": "Gateway_Food", "Color": food_color},
        {"Label": "Gateway_Water", "Color": water_color},
        {"Label": "Gateway_Air", "Color": air_color},
        {"Label": "Gateway_Waste", "Color": waste_color}
        
    ],
    data_collector_name="datacollector"
)

"""
activity_chart_2 = ChartModule(
    [
        {"Label": "Gateway_Exploration", "Color": exploration_color},
        {"Label": "Gateway_Science", "Color": science_color},
        {"Label": "Gateway_Assembly", "Color": assembly_color},
        {"Label": "Gateway_Maintenance", "Color": maintenance_color},
        {"Label": "Gateway_Troubleshooting", "Color": troubleshooting_color}

        
        
    ],
    data_collector_name="datacollector"
)
"""

resource_chart_3 = ChartModule(
    [
         {"Label": "Base_Exploration", "Color": exploration_color},
         {"Label": "Base_Infrastructure", "Color": infrastructure_color}
        
    ],
    data_collector_name="datacollector"
)


resource_chart_4 = ChartModule(
    [
         {"Label": "Base_Equipment_Consumables", "Color": base_equipment_consumables_color},
         {"Label": "Base_Equipment_Durables", "Color": base_equipment_durables_color},
         {"Label": "Gateway_Equipment_Consumables", "Color": gateway_equipment_consumables_color},
         {"Label": "Gateway_Equipment_Durables", "Color": gateway_equipment_durables_color}
         
    ],
    data_collector_name="datacollector"
)


synthetic_tlx_chart = ChartModule(
    [
        {"Label": "Synthetic_TLX_Score", "Color": "black"}
    ],
    data_collector_name="datacollector"
)


technology_chart = ChartModule(
    [
        {"Label": "Technology_Level", "Color": "purple"}
    ],
    data_collector_name="datacollector"
)


energy_chart = ChartModule(
    [
        {"Label": "Base_Energy", "Color": science_color},
        {"Label": "Gateway_Energy", "Color": exploration_color}
    ],
    data_collector_name="datacollector"
)


model_params = {
    "A": Slider("Number of Astronauts", 4, 1, 10, 1,
                               description="Choose how many astronauts to " \
                               "include in the model"),
    "R": Slider("Number of Rovers", 2, 1, 10, 1,
                               description="Choose how many rovers to " \
                                   "include in the model"),
    "width": 50,
    "height": 50
    #"seed": 42
}

server = ModularServer(Moon,
                       [grid,  
                        tension_chart,
                        coping_capacity_chart,
                        activity_chart_1,
                        activity_chart_2,
                        resource_chart_1,
                        resource_chart_2,
                        resource_chart_3,
                        resource_chart_4,
                        synthetic_tlx_chart,
                        technology_chart,
                        energy_chart],
                       "Lunar Base Agent-Based Model (ABM)",
                       model_params)

#Launches visual display (initial port = 8521)
# server.port = 8521
# server.launch()
# http://127.0.0.1:8521/

def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))  # Bind to a free port provided by the host.
        return s.getsockname()[1]

server.port = find_free_port()
server.launch()


