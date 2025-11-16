Lunar Base ABM

Coded in Python using Mesa library (https://mesa.readthedocs.io/latest/).

Description: The Lunar Base ABM integrates concepts from complexity
 science, human psychological factors, and agent-based modeling to understand 
 the social and operational dynamics of a Lunar Base in an extreme environment.
 Each astronaut and rover operates autonomously but also interacts with each
 other and contributes to the overall space mission by accomplishing necessary
 tasks and producing or consuming resources. The Lunar Base ABM utilizes the
 Agent Zero model for decision-making and task accomplishment, incorporating
 professional skills, personal and interpersonal emotional factors, and learning
 based on the performance of repetitive tasks. Through the interactions between
 agents and the environment, the model can be used to benchmark performance
 using NASA’s TLX methodology while accounting for the psychological stress
 that accompanies working in extreme environments.

 Agents.py: Contains all the agent class objects (e.g., Astronaut, Rover, Moon_Base, etc.) with attributes and functions (including the ABM step function)
 
 Lunar_Base_ABM.py: Contains the Moon manager class to run the ABM, global parameters, and the output reporting fields.
 
 Run_visual.py: Visual output of Lunar Base ABM. User inputs include number of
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

 Run_no_visual.py: Provides 2 csv output files of the model and agent reporters 
 for the Lunar Base ABM.
