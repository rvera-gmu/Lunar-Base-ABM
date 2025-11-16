# -*- coding: utf-8 -*-
"""
Lunar Base ABM - Run Code (no visual)

Description: Provide 2 csv output files of the model and agent reporters 
for the Lunar Base ABM.
 
Last Updated: 11/13/2025
"""


from Lunar_Base_ABM import Moon


# Run model without visual interface
# Moon parameters (num of astronauts, number of rovers, x max, y max)
model = Moon(4, 2, 50, 50)
             #, seed=42)
for i in range(2016):
    model.step()

# save the agent data to csv
agent_results = model.datacollector.get_agent_vars_dataframe()
filtered_agent_results = agent_results[(agent_results['Type'] == 'Astronaut') 
                                       | (agent_results['Type'] == 'Rover')
                                       | (agent_results['Type'] == 'Moon_Base')
                                       | (agent_results['Type'] == 'Gateway')
                                       | (agent_results['Type'] == 'Shuttle')
                                       | (agent_results['Type'] == 'Moon_Lander')
                                       | (agent_results['Type'] == 'Task')]
filtered_agent_results.to_csv("agent_results.csv")

# save the model data to csv
model_results = model.datacollector.get_model_vars_dataframe()
model_results.to_csv("model_results.csv")
