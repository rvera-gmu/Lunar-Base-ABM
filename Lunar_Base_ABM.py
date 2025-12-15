# -*- coding: utf-8 -*-
"""
Lunar Base ABM - Environment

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
 
Last Updated: 12/14/2025
"""


from mesa import Model, DataCollector
from mesa.time import RandomActivationByType
from mesa.space import MultiGrid

import random
import math
import statistics
import numpy as np
from scipy.spatial.distance import pdist
from collections import Counter


from Agents import Astronaut, Rover, Task
from Agents import Moon_Base, Gateway, Shuttle, Moon_Lander


# Start of datacollector functions

# Diversity Entropy Function (Output metric)
def get_skill_diversity_entropy(model):
    astronauts = [a for a in model.schedule.agents if isinstance(a, Astronaut)]
    if len(astronauts) == 0:
        return 0.0

    # --- Skill Entropy ---
    skill_matrix = np.array([
        [a.eva_skill, a.science_skill, a.engineering_skill, a.flightops_skill]
        for a in astronauts
    ])
    skill_variances = np.var(skill_matrix, axis=0)
    total_variance = np.sum(skill_variances)

    if total_variance == 0:
        skill_entropy = 0.0
    else:
        p = skill_variances / total_variance
        epsilon = 1e-10
        skill_entropy = -np.sum(p * np.log2(p + epsilon)) / np.log2(4)  # Normalize to [0,1]

    # --- Personality Type Entropy ---
    personality_counts = Counter([a.personality_type for a in astronauts])
    total = sum(personality_counts.values())
    personality_probs = [count / total for count in personality_counts.values()]
    personality_entropy = -sum(p * np.log2(p + 1e-10) for p in personality_probs) / np.log2(4)

    # --- Combined Diversity Entropy ---
    return round((skill_entropy + personality_entropy) / 2, 4)

# Diversity Euclidean Function (Output metric)
def get_skill_diversity_euclidean(model):
    astronauts = [a for a in model.schedule.agents if a.type == 'Astronaut']
    if len(astronauts) < 2:
        return 0.0  # Need at least two astronauts to compute distance

    vectors = []
    for a in astronauts:
        skill_vector = [a.eva_skill, a.science_skill, a.engineering_skill, a.flightops_skill]
        personality_vector = [0, 0, 0, 0]
        if 1 <= a.personality_type <= 4:
            personality_vector[a.personality_type - 1] = 1
        combined_vector = skill_vector + personality_vector
        vectors.append(combined_vector)

    matrix = np.array(vectors)
    distances = pdist(matrix, metric='euclidean')
    avg_distance = np.mean(distances)

    # Normalize by max theoretical distance
    max_distance = np.sqrt(6)  # 4 skills + 2 from 1-hot personality
    normalized_distance = avg_distance / max_distance

    return round(normalized_distance, 4)


# Output return functions
def get_base_tension (model):
    """return average of base_tension"""

    base_tension = statistics.mean([x.tension for x in model.schedule.agents 
                      if x.type == 'Astronaut' and x.location == 'moon'])
    return round(base_tension,2)

def get_gateway_tension (model):
    """return average of gateway_tension"""

    gateway_tension = statistics.mean([x.tension for x in model.schedule.agents 
                      if x.type == 'Astronaut' and x.location == 'gateway'])
    return round(gateway_tension,2)

def get_all_tension (model):
    """return average of all_tension"""

    all_tension = statistics.mean([x.tension for x in model.schedule.agents 
                      if x.type == 'Astronaut'])
    return round(all_tension,2)

def get_base_coping_capacity (model):
    """return average of base_coping_capacity"""

    base_coping_capacity = statistics.mean([x.coping_capacity for x in model.schedule.agents 
                      if x.type == 'Astronaut' and x.location == 'moon'])
    return round(base_coping_capacity,2)

def get_gateway_coping_capacity (model):
    """return average of gateway_coping_capacity"""

    gateway_coping_capacity = statistics.mean([x.coping_capacity for x in model.schedule.agents 
                      if x.type == 'Astronaut' and x.location == 'gateway'])
    return round(gateway_coping_capacity,2)

def get_all_coping_capacity (model):
    """return average of all_coping_capacity"""

    all_coping_capacity = statistics.mean([x.coping_capacity for x in model.schedule.agents 
                      if x.type == 'Astronaut'])
    return round(all_coping_capacity,2)

def get_base_food (model):
    """return number of base_food"""

    base_food = sum([x.base_food for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_food,2)

def get_base_air (model):
    """return number of base_air"""

    base_air = sum([x.base_air for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_air,2)

def get_base_water (model):
    """return number of base_water"""

    base_water = sum([x.base_water for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_water,2)

def get_base_infrastructure (model):
    """return number of base_infrastructure"""

    base_infrastructure = sum([x.base_infrastructure for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_infrastructure,2)

def get_base_equipment_consumables (model):
    """return number of base_equipment_consumables"""

    base_equipment_consumables = sum([x.equipment_consumables for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_equipment_consumables,2)

def get_base_equipment_durables (model):
    """return number of base_equipment_durables"""

    base_equipment_durables = sum([x.equipment_durables for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_equipment_durables,2)

def get_base_waste (model):
    """return number of base_waste"""

    base_waste = sum([x.base_waste for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_waste,2)

def get_base_exploration (model):
    """return number of base_exploration"""

    base_exploration = sum([x.base_exploration for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_exploration,2)

def get_base_science (model):
    """return number of base_science"""

    base_science = sum([x.base_science for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_science,2)

def get_base_assembly (model):
    """return number of base_assembly"""

    base_assembly = sum([x.base_assembly for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_assembly,2)

def get_base_maintenance (model):
    """return number of base_maintenance"""

    base_maintenance = sum([x.base_maintenance for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_maintenance,2)

def get_base_troubleshooting (model):
    """return number of base_troubleshooting"""

    base_troubleshooting = sum([x.base_troubleshooting for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_troubleshooting,2)

def get_base_mission_planning (model):
    """return number of base_mission_planning"""

    base_mission_planning = sum([x.base_mission_planning for x in model.schedule.agents 
                      if x.type == 'Moon_Base'])
    return round(base_mission_planning,2)

def get_gateway_food (model):
    """return number of gateway_food"""

    gateway_food = sum([x.gateway_food for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_food,2)

def get_gateway_air (model):
    """return number of gateway_air"""

    gateway_air = sum([x.gateway_air for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_air,2)

def get_gateway_water (model):
    """return number of gateway_water"""

    gateway_water = sum([x.gateway_water for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_water,2)

def get_gateway_equipment_consumables (model):
    """return number of gateway_equipment_consumables"""

    gateway_equipment_consumables = sum([x.equipment_consumables for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_equipment_consumables,2)

def get_gateway_equipment_durables (model):
    """return number of gateway_equipment_durables"""

    gateway_equipment_durables = sum([x.equipment_durables for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_equipment_durables,2)

def get_gateway_waste (model):
    """return number of gateway_waste"""

    gateway_waste = sum([x.gateway_waste for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_waste,2)

def get_gateway_exploration (model):
    """return number of gateway_exploration"""

    gateway_exploration = sum([x.gateway_exploration for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_exploration,2)

def get_gateway_science (model):
    """return number of gateway_science"""

    gateway_science = sum([x.gateway_science for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_science,2)

def get_gateway_assembly (model):
    """return number of gateway_assembly"""

    gateway_assembly = sum([x.gateway_assembly for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_assembly,2)

def get_gateway_maintenance (model):
    """return number of gateway_maintenance"""

    gateway_maintenance = sum([x.gateway_maintenance for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_maintenance,2)

def get_gateway_troubleshooting (model):
    """return number of gateway_troubleshooting"""

    gateway_troubleshooting = sum([x.gateway_troubleshooting for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_troubleshooting,2)

def get_gateway_mission_planning (model):
    """return number of gateway_mission_planning"""

    gateway_mission_planning = sum([x.gateway_mission_planning for x in model.schedule.agents 
                      if x.type == 'Gateway'])
    return round(gateway_mission_planning,2)

def get_synthetic_tlx_score(model):
    all_tension = get_all_tension(model)
    all_coping = get_all_coping_capacity(model)

    t_scaled = all_tension

  
    c_scaled = all_coping

    # Normalize Tasks (observed range: 350 to 900 based on Monte Carlo)
    task_vars = [
        get_base_mission_planning(model),
        get_base_science(model),
        get_base_assembly(model),
        get_base_maintenance(model),
        get_base_troubleshooting(model),
        get_base_exploration(model),
        get_base_infrastructure(model),
        get_gateway_mission_planning(model),
        get_gateway_science(model),
        get_gateway_assembly(model),
        get_gateway_maintenance(model),
        get_gateway_troubleshooting(model),
        get_gateway_exploration(model)
    ]
    total_tasks = sum(task_vars)
    task_min, task_max = 350, 900
    task_scaled = 1 - (total_tasks - task_min) / (task_max - task_min)
    task_scaled = max(0, min(1, task_scaled))

    # Weighted average of all three + scaling factor
    
    # Uncalibrated Synthetic TLX Score
    '''
    synthetic_tlx = 100 * (
        model.tlx_weight_tension * t_scaled +
        model.tlx_weight_coping * (1 - c_scaled) +
        model.tlx_weight_task * task_scaled
    )
    '''
    
    # Calibrated Synthetic TLX Score based on Monte Carlo
     
    mu_1 = 32
    sd_1 = 11
    mu_2 = 60
    sd_2 = 12
    
    synthetic_tlx = mu_2 + (sd_2/sd_1) * (100 * (
        model.tlx_weight_tension * t_scaled +
        model.tlx_weight_coping * (1 - c_scaled) +
        model.tlx_weight_task * task_scaled
        ) - mu_1)

    
    # --- Clamp TLX score between 0 and 100 ---
    synthetic_tlx = max(0, min(100, synthetic_tlx))

    return round(synthetic_tlx, 2)

def get_base_energy (model):
    """Return current energy level of the Moon Base"""
    return sum([x.energy for x in model.schedule.agents if x.type == 'Moon_Base'])

def get_gateway_energy(model):
    """Return current energy level of the Gateway"""
    return sum([x.energy for x in model.schedule.agents if x.type == 'Gateway'])



# Manager class to run Moon SpaceModel with Astronaut and Rover agents
class Moon(Model):

    def __init__(self, A, R, width, height, seed=None,
                 # User defined input parameters
                 radiation_prob = random.triangular(0.005, 0.024, 0.012),
                 impact_prob = 0.80,
                 regolith_prob = random.triangular(0.05, 0.17, 0.11),
                 quake_prob = 0.00096,
                 base_durable_prob = random.triangular(0.0001, 0.0008, 0.00045),
                 gateway_durable_prob = random.triangular(0.0001, 0.0008, 0.00045),
                 shuttle_accident_prob = 0.064516,
                 unexpected_task_prob = random.random(),
                 learning_rate = 0.85,
                 initial_technology = 0.5,
                 tlx_weight_tension = 0.333,
                 tlx_weight_coping = 0.333,
                 tlx_weight_task = 0.333):

        
        super().__init__()
        
        
        # --- Random seed control ---
        self.seed = seed
        if seed is not None:
            import numpy as np, random
            random.seed(seed)
            np.random.seed(seed)
            self.random.seed(seed)  # Mesa internal RNG
            
        self.num_astro = A
        self.num_rover = R
        
        # Create multigrid layout (more than 1 agent can occupy a square,
        # non-wrap around)
        self.grid = MultiGrid(width, height, False)
        
        # Create scheduler and assign it to the model
        self.schedule = RandomActivationByType(self)

        # Time-tracking stats
        self.num_earth_hours = 0
        self.num_earth_days = 0
        self.num_earth_weeks = 0
        self.num_earth_shipments = 0
        self.num_earth_ship_success = 0
        self.num_earth_years = 0
        self.num_lunar_days = 0
        self.num_shuttle_accidents = 0
        
        # Technology learning curve parameters
        self.cumulative_tasks = 0
        # self.learning_rate = 0.85  # or parameterize this
        self.technology_level = initial_technology
        
                
        
        # Time of day in Earth hours (24 hours per day) used for daily schedule
        self.time_of_day = 0    
        self.agent_id = 0
    
    
        # Split half the Astronauts in the moon base and half in the gateway
        base_A = self.num_astro // 2
        gateway_A = self.num_astro - base_A
    
        # Create Gateway
        # Note: Even though we specify a random location for the gateway, 
        # we do not add to the lunar grid. This is to give a virtual location for
        # astronauts on the gateway
        gateway_x = self.grid.width - 1
        gateway_y = self.grid.height - 1
        self.gateway = Gateway(self.agent_id, self, (gateway_x, gateway_y),gateway_A)
        self.schedule.add(self.gateway)
        self.agent_id += 1
        

        # Create Moon_Base agent
        # Randomly place Moon_Base ensuring it does not overlap with Gateway
        while True:
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            if (x, y) != (gateway_x, gateway_y):
                break
        
        
        self.moon_base = Moon_Base(self.agent_id, self, (x,y), base_A, R)
        self.schedule.add(self.moon_base)
        self.grid.place_agent(self.moon_base, (x,y))
        self.agent_id += 1
        
                
        # Create Shuttle
        self.shuttle = Shuttle(self.agent_id, self, gateway_A, base_A)
        self.schedule.add(self.shuttle)
        self.agent_id += 1
        
        # Create Moon_Lander
        self.lander = Moon_Lander(self.agent_id, self, gateway_A, base_A)
        self.schedule.add(self.lander)
        self.agent_id += 1
        
        
        # Initialize exogenous parameters

        self.unexpected_task_prob = unexpected_task_prob
        self.shuttle.shuttle_accident = shuttle_accident_prob
        self.moon_base.radiation = radiation_prob
        self.moon_base.impact_gardening = impact_prob
        self.moon_base.regolith = regolith_prob
        self.moon_base.moonquake = quake_prob
        self.moon_base.durables_prob = base_durable_prob
        self.gateway.durables_prob = gateway_durable_prob
        self.learning_rate = learning_rate
        self.initial_technology = initial_technology
        
        self.tlx_weight_tension = tlx_weight_tension
        self.tlx_weight_coping = tlx_weight_coping
        self.tlx_weight_task = tlx_weight_task
        self.grief_class_probs = getattr(self, 'grief_class_probs', [0.08, 0.12, 0.14, 0.66])
        self.grief_penalties   = getattr(self, 'grief_penalties',   [0.62, 0.35, 0.25, 0.07])
        
        # Bereavement parameters
        self.bereavement_applied = False
        # Class probabilities: [Chronic, Delayed, Recovery, Resilient]
        self.grief_class_probs = [0.08, 0.12, 0.14, 0.66]
        # % penalties by class
        self.grief_penalties = [0.62, 0.35, 0.25, 0.07]
        

        # Create Astronaut agents
          
        # Place initial Astronaut locations in the gateway
        # Note: Even though we specify a random location for the gateway, 
        # we do not add to the lunar grid. This is to give a virtual location for
        # astronauts on the gateway
        for i in range(gateway_A):
            a = Astronaut(self.agent_id, self, (gateway_x, gateway_y), 
                              self.moon_base, self.gateway, 'gateway')
            # Add the agent to the scheduler
            self.schedule.add(a)
            self.agent_id += 1


        # Place initial Astronaut location in the moon base           
        '''
        # Used for multiple moon bases
        base_location = self.random.choice([z for z in 
                                          self.schedule.agents 
                                          if z.type == 'Moon_Base'])
        (x, y) = base_location.pos
        '''
        (x,y) = self.moon_base.pos
        
        
        for j in range(base_A):
            a = Astronaut(self.agent_id, self, (x,y), self.moon_base, self.gateway,
                              'moon')
            # Add the agent to the scheduler
            self.schedule.add(a)
            # Add the agent to a random grid cell
            self.grid.place_agent(a, (x, y))
            self.agent_id += 1
            
                      

        # Create Rover agents
        for i in range(self.num_rover):
                        
            # Place initial rover location in the moon base
            '''
            # Used for multiple moon bases
            base_location = self.random.choice([z for z in 
                                         self.schedule.agents 
                                         if z.type == 'Moon_Base']) 
            (x, y) = base_location.pos            
            '''
            (x,y) = self.moon_base.pos
           
            
            # Place initial rover location in random moon location
            # x = self.random.randrange(self.grid.width)
            # y = self.random.randrange(self.grid.height)          
            
            
            r = Rover(self.agent_id, self, (x,y), self.moon_base, 'rover')
            
            # Add the agent to the scheduler
            self.schedule.add(r)
            # Add the agent to a random grid cell

            self.grid.place_agent(r, (x, y))
            self.agent_id += 1
       
        
            
        # Model output variables for output csv file
        model_reporters = {
            "Num_Earth_Hours": lambda m: getattr(m, "num_earth_hours", None),
            "Num_Earth_Days": lambda m: getattr(m, "num_earth_days", None),
            "Num_Earth_Weeks": lambda m: getattr(m, "num_earth_weeks", None),
            "Num_Earth_Years": lambda m: getattr(m, "num_earth_years", None),
            "Num_Lunar_Days": lambda m: getattr(m, "num_lunar_days", None),
            "Time_Of_Day": lambda m: getattr(m, "time_of_day", None),
            "Astronauts": lambda m: m.schedule.get_type_count(Astronaut),
            "Rovers": lambda m: m.schedule.get_type_count(Rover),
            "Base_Tension": get_base_tension,
            "Gateway_Tension": get_gateway_tension,
            "Base_Coping_Capacity": get_base_coping_capacity,
            "Gateway_Coping_Capacity": get_gateway_coping_capacity,
            "Base_Food": get_base_food,
            "Base_Air": get_base_air,
            "Base_Water": get_base_water,
            "Base_Infrastructure": get_base_infrastructure,
            "Base_Equipment_Consumables": get_base_equipment_consumables,
            "Base_Equipment_Durables": get_base_equipment_durables,
            "Base_Waste": get_base_waste,
            "Base_Exploration": get_base_exploration,
            "Base_Science": get_base_science,
            "Base_Assembly": get_base_assembly,
            "Base_Maintenance": get_base_maintenance,
            "Base_Troubleshooting": get_base_troubleshooting,
            "Base_Mission_Planning": get_base_mission_planning,
            "Gateway_Food": get_gateway_food,
            "Gateway_Air": get_gateway_air,
            "Gateway_Water": get_gateway_water,
            "Gateway_Equipment_Consumables": get_gateway_equipment_consumables,
            "Gateway_Equipment_Durables": get_gateway_equipment_durables,
            "Gateway_Waste": get_gateway_waste,
            "Gateway_Exploration": get_gateway_exploration,
            "Gateway_Science": get_gateway_science,
            "Gateway_Assembly": get_gateway_assembly,
            "Gateway_Maintenance": get_gateway_maintenance,
            "Gateway_Troubleshooting": get_gateway_troubleshooting,
            "Gateway_Mission_Planning": get_gateway_mission_planning,
            "Num_Earth_Shipments" : lambda m: getattr(m, "num_earth_shipments", None),
            "Num_Earth_Shipment_Success" : lambda m: getattr(m, "num_earth_ship_success", None),
            "Num_Shuttle_Accidents" : lambda m: getattr(m, "num_shuttle_accidents", None),
            "Synthetic_TLX_Score": get_synthetic_tlx_score,
            "Technology_Level": lambda m: getattr(m, "technology_level", None),
            "Base_Energy": get_base_energy,
            "Gateway_Energy": get_gateway_energy,
            "Skill_Diversity_Entropy": get_skill_diversity_entropy,
            "Skill_Diversity_Euclidean": get_skill_diversity_euclidean,
        }

        
        # Agent output variables for output csv file
        agent_reporters = {

            "Time_Of_Day": lambda x: getattr(x, "time_of_day", None),            
            "Type": lambda x: getattr(x, "type", None),
            "Physical_Health": lambda x: getattr(x, "physical_health", None),
            #"Psychological_Health": lambda x: getattr(x, "psychological_health", None),
            "Coping_Capacity": lambda x: getattr(x, "coping_capacity", None),
            "Tension": lambda x: getattr(x, "tension", None),
            "EVA_Skill": lambda x: getattr(x, "eva_skill", None),
            "Science_Skill": lambda x: getattr(x, "science_skill", None),
            "Engineering_Skill": lambda x: getattr(x, "engineering_skill", None),
            "FlightOps_Skill": lambda x: getattr(x, "flightops_skill", None),
            "Infrastructure_Skill": lambda x: getattr(x, "infrastructure_skill", None),
            "Exploration_Skill": lambda x: getattr(x, "exploration_skill", None),
            "Personality_Type": lambda x: getattr(x, "personality_type", None),
            "New_Food": lambda x: getattr(x, "new_food", None),
            "New_Water": lambda x: getattr(x, "new_water", None),
            "New_Air": lambda x: getattr(x, "new_air", None),
            "New_Waste": lambda x: getattr(x, "new_waste", None),
            "New_Exploration": lambda x: getattr(x, "new_exploration", None),
            "New_Infrastructure": lambda x: getattr(x, "new_infrastructure", None),
            "New_Science": lambda x: getattr(x, "new_science", None),
            "New_Assembly": lambda x: getattr(x, "new_assembly", None),
            "New_Maintenance": lambda x: getattr(x, "new_maintenance", None),
            "New_Troubleshooting": lambda x: getattr(x, "new_troubleshooting", None),
            "New_Mission_Planning": lambda x: getattr(x, "new_mission_planning", None),
            "Removed_Waste": lambda x: getattr(x, "removed_waste", None),
            "Consumed_Food": lambda x: getattr(x, "consumed_food", None),
            "Consumed_Water": lambda x: getattr(x, "consumed_water", None),
            "Consumed_Air": lambda x: getattr(x, "consumed_air", None),
            "Energy": lambda x: getattr(x, "energy", None),
            "Mobility": lambda x: getattr(x, "mobility", None),
            "Pos": lambda x: getattr(x, "pos", None),
            "Location": lambda x: getattr(x, "location", None),
            "In Base": lambda x:getattr(x,"in_base",None),
            "In Rover": lambda x:getattr(x,"in_rover",None),          
            "Base_Food": lambda x:getattr(x,"base_food",None),
            "Base_Air": lambda x:getattr(x,"base_air",None),
            "Base_Water": lambda x:getattr(x,"base_water",None),
            "Base_Infrastructure": lambda x:getattr(x,"base_infrastructure",None),
            "Base_Equipment_Consumables": lambda x:getattr(x,"base_equipment_consumables",None),
            "Base_Equipment_Durables": lambda x:getattr(x,"base_equipment_durables",None),
            "Base_Waste": lambda x:getattr(x,"base_waste",None),
            "Base_Exploration": lambda x:getattr(x,"base_exploration",None),
            "Base_Science": lambda x:getattr(x,"base_science",None),
            "Base_Assembly": lambda x:getattr(x,"base_assembly",None),
            "Base_Maintenance": lambda x:getattr(x,"base_maintenance",None),
            "Base_Troubleshooting": lambda x:getattr(x,"base_troubleshooting",None),
            "Base_Mission_Planning": lambda x:getattr(x,"base_mission_planning",None),            
            "Gateway_Food": lambda x:getattr(x,"gateway_food",None),
            "Gateway_Air": lambda x:getattr(x,"gateway_air",None),
            "Gateway_Water": lambda x:getattr(x,"gateway_water",None),
            "Gateway_Waste": lambda x:getattr(x,"gateway_waste",None),
            "Gateway_Equipment_Consumables": lambda x:getattr(x,"gateway_equipment_consumables",None),
            "Gateway_Equipment_Durables": lambda x:getattr(x,"gateway_equipment_durables",None),
            "Gateway_Exploration": lambda x:getattr(x,"gateway_exploration",None),
            "Gateway_Science": lambda x:getattr(x,"gateway_science",None),
            "Gateway_Assembly": lambda x:getattr(x,"gateway_assembly",None),
            "Gateway_Maintenance": lambda x:getattr(x,"gateway_maintenance",None),
            "Gateway_Troubleshooting": lambda x:getattr(x,"gateway_troubleshooting",None),
            "Gateway_Mission_Planning": lambda x:getattr(x,"gateway_mission_planning",None),
            "Task_Type": lambda x:getattr(x,"task_type",None),
            "Skill_1": lambda x:getattr(x,"skill_1",None),
            "Skill_2": lambda x:getattr(x,"skill_2",None),            
            "Worker_1_Id": lambda x:getattr(x,"worker_1_id",None),
            "Worker_2_Id": lambda x:getattr(x,"worker_2_id",None),
            "Start_Time": lambda x:getattr(x,"start_time",None),
            "Unexpected_Task": lambda x:getattr(x,"unexpected_task",None),
            "Unexpected_Type": lambda x:getattr(x,"unexpected_type",None),
            "Task_Assigned": lambda x:getattr(x,"task_assigned",None),
            "Complete_Flag": lambda x:getattr(x,"complete_flag",None),
            "Alert_System": lambda x:getattr(x,"alert_system",None),
            "Return_To_Base": lambda x:getattr(x,"return_to_base",None),
            "Well_Being_Score": lambda x:getattr(x,"well_being_score",None),
            "Emotional_Penalty": lambda x:getattr(x,"emotional_penalty",None)
        }
        
        
                             
        self.datacollector = DataCollector(
            model_reporters = model_reporters,
            agent_reporters= agent_reporters,
        )



    # Learning curve algorithm
    def update_technology(self):
        if self.cumulative_tasks > 0:
            alpha = math.log2(1 / self.learning_rate)  # e.g., log2(1/0.85) ≈ 0.234
            self.technology_level = self.initial_technology * (self.cumulative_tasks ** alpha)

    

    def apply_bereavement_penalty(self, deceased_id=None):
        # One-time bereavement penalty on surviving astronauts
        import random
        try:
            from Agents import Astronaut
        except Exception:
            Astronaut = None
    
        probs     = getattr(self, "grief_class_probs", [0.08, 0.12, 0.14, 0.66])
        penalties = getattr(self, "grief_penalties",  [0.62, 0.35, 0.25, 0.07])
    
        cumulative = []
        s = 0.0
        for p in probs:
            s += float(p)
            cumulative.append(s)
    
        def sample_penalty(u):
            for pen, c in zip(penalties, cumulative):
                if u <= c:
                    return float(pen)
            return float(penalties[-1])
    
        try:
            astronauts = list(self.schedule.agents_by_type[Astronaut].values())
        except Exception:
            astronauts = [a for a in self.schedule.agents if getattr(a, "type", "") == "Astronaut"]
    
        for a in astronauts:
            if deceased_id is not None and getattr(a, "unique_id", None) == deceased_id:
                continue
            if getattr(a, "is_dead", False):
                continue
            if getattr(a, "bereavement_penalty_applied", False):
                continue
    
            pen = sample_penalty(random.random())
            a.coping_capacity = max(0.0, a.coping_capacity * (1.0 - pen))
            a.bereavement_penalty_applied = True
            a.emotional_penalty = max(getattr(a, "emotional_penalty", 0.0), pen)



    def step(self):

        # Model Scheduler - define steps for all agents

        # Fallback worker object when no astronaut is available
        class _Dummy:
            unique_id = 0
        
        # Function used to find the astronaut with the highest skill (
        # exploration, assembly, science, maintenance, troubleshooting,
        # and mission planning) for task allocation
        def get_astronaut_with_highest_skill(self, task_type, location):
            astronauts_in_base = [x for x in self.schedule.agents 
                                  if x.type == 'Astronaut' and x.location == location]
                        
            if not astronauts_in_base:
                return _Dummy()
            elif task_type == 1:
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.eva_skill)
            elif task_type == 2:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)
            elif task_type == 3:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.science_skill)
            elif task_type == 4:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)
            elif task_type == 5:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)        
            else:
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.flightops_skill) 

        
        # Function used to find a partner for the astronaut with the highest
        # skill
        def get_astronaut_partner(self, task_type, worker_1, location):
            if not worker_1:
                return _Dummy()
            
          
            astronauts_in_base = [x for x in self.schedule.agents 
                                  if x.type == 'Astronaut' and x.location == location
                                  and x.unique_id != worker_1.unique_id]
            
            if not astronauts_in_base:
                return _Dummy()
            elif task_type == 1:
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.eva_skill)
            elif task_type == 2:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)
            elif task_type == 3:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.science_skill)
            elif task_type == 4:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)
            elif task_type == 5:        
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.engineering_skill)        
            else:
                return max(astronauts_in_base, key=lambda 
                           astronaut: astronaut.flightops_skill)

        
        """Advance the model by one step (1 tick = 1 earth hour)"""
       
        # Update time and display stats
        self.num_earth_hours += 1
        self.num_earth_days = self.num_earth_hours // 24
        self.num_earth_weeks = self.num_earth_days // 7
        self.num_earth_years = self.num_earth_weeks // 7
        
        self.num_lunar_hours = self.num_earth_hours // 29.5
        self.num_lunar_days = self.num_earth_days // 29.5
        
        
        self.time_of_day += 1
        # Reset time of day every 24 hours
        if self.num_earth_hours % 25 == 0:
            self.time_of_day = 1
        
        # Reset resource new counters
        total_new_food = 0
        total_new_water = 0
        total_new_air = 0
        
        
        # Reset task counters
        total_new_exploration = 0
        total_new_infrastructure = 0
        
        total_new_assembly = 0
        total_new_science = 0
        total_new_maintenance = 0
        total_new_troubleshooting = 0
        total_new_mission_planning = 0
        
        
               
        
        if self.time_of_day == 3:
              
               # Create Mission Planning Task (6) for moonbase and gateway
              
               location = 'moon'
               task_type = 6
                         
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               location = 'gateway'
               task_type = 6
                         
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
       
        
        
        if self.time_of_day == 4:
               # Create Science Task (3), Maintenance Task (4),
               # Troubleshooting Task (5), and Assembly Task (2)
               
               location = 'moon'
               task_type = random.randint(2,5)
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               location = 'gateway'
               task_type = random.randint(2,5)
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
       
        
        if self.time_of_day == 5:
            
               # Create Rover Exploration (1) or Infrastructure (7) task              
               location = 'rover'

               rovers = [x for x in self.schedule.agents 
                                      if x.type == 'Rover']               
               for x in range(1, len(rovers) + 1):
                   task_type = random.choice([1, 7])
                   self.task = Task(self.agent_id, self, task_type, 0, 0, 0,
                                self.time_of_day, 'normal', 0, location, 0)
                   self.schedule.add(self.task)
                   self.agent_id += 1
        
        
        if self.time_of_day == 6:
               # Create Mission Planning Task (6)
               
               location = 'moon'
               task_type = 6
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               
               location = 'gateway'
               task_type = 6
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               
               # Create Rover Exploration (1) or Infrastructure (7) task              
               location = 'rover'

               rovers = [x for x in self.schedule.agents 
                                      if x.type == 'Rover']               
               for x in range(1, len(rovers) + 1):
                   task_type = random.choice([1, 7])
                   self.task = Task(self.agent_id, self, task_type, 0, 0, 0,
                                self.time_of_day, 'normal', 0, location, 0)
                   self.schedule.add(self.task)
                   self.agent_id += 1
                   
        if self.time_of_day == 7:

               # Create Rover Exploration (1) or Infrastructure (7) task              
               location = 'rover'

               rovers = [x for x in self.schedule.agents 
                                      if x.type == 'Rover']               
               for x in range(1, len(rovers) + 1):
                   task_type = random.choice([1, 7])
                   self.task = Task(self.agent_id, self, task_type, 0, 0, 0,
                                self.time_of_day, 'normal', 0, location, 0)
                   self.schedule.add(self.task)
                   self.agent_id += 1
        
        
        if self.time_of_day in range(8,12):
               # Create Task
               # Randomly select the EVA Activity (Exploration(1), 
               # Science(3))
               location = 'moon'
               task_type = random.choice([1,3])
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               
               # Create EVA maintenance task at Gateway
               location = 'gateway'
               task_type = 4
          
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
               
               self.task = Task(self.agent_id, self, task_type, 
                                worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                                self.time_of_day, 'normal', 0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               
               # Create Rover Exploration (1) or Infrastructure (7) task              
               location = 'rover'

               rovers = [x for x in self.schedule.agents 
                                      if x.type == 'Rover']               
               for x in range(1, len(rovers) + 1):
                   task_type = random.choice([1, 7])
                   self.task = Task(self.agent_id, self, task_type, 0, 0, 0,
                                self.time_of_day, 'normal', 0, location, 0)
                   self.schedule.add(self.task)
                   self.agent_id += 1
    
        
        if self.time_of_day == 12:

               # Create Rover Exploration (1) or Infrastructure (7) task              
               location = 'rover'

               rovers = [x for x in self.schedule.agents 
                                      if x.type == 'Rover']               
               for x in range(1, len(rovers) + 1):
                   task_type = random.choice([1, 7])
                   self.task = Task(self.agent_id, self, task_type, 0, 0, 0,
                                self.time_of_day, 'normal', 0, location, 0)
                   self.schedule.add(self.task)
                   self.agent_id += 1    
    
        
        if self.time_of_day == 13:
               # Create Mission Planning Task (6)
               
               location = 'moon'
               task_type = 6
         
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
              
               self.task = Task(self.agent_id, self, task_type, 
                               worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                               self.time_of_day,'normal',  0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1
               
               location = 'gateway'
               task_type = 6
         
               worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
               worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
              
               self.task = Task(self.agent_id, self, task_type, 
                               worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 0,
                               self.time_of_day,'normal',  0, location, 0)
               self.schedule.add(self.task)
               self.agent_id += 1

        
        
        
        # Create Unexpected Moon Base Astronaut Task
        
        unexpected_tasks = [x for x in self.schedule.agents if getattr(x,'type','')=='Task' and getattr(x,'unexpected_task',0)==1 and getattr(x,'location',None)=='moon'] 
        
        # unexpected_task_prob = 0.01
        
        if (len(unexpected_tasks) == 0):
            unexpected_time_of_day = 0
            
   
        # Check if unexpected task is triggered by chance, radiation, impact
        # gardening, moon quake, or regolith and activate moon_base alert_system
                    
        if self.time_of_day == 1: 
            
            if (random.random() < self.unexpected_task_prob          
            and len(unexpected_tasks) == 0):
            
                # Unexpected tasks starts randomly when the Astronauts are in the
                # lunar base
                unexpected_time_of_day = random.randint(2,23)
                unexpected_type = 'unexpected'
                self.moon_base.alert_system = 1
                
                location = 'moon'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
        
            elif (random.random() < self.moon_base.radiation 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(2,23)
                unexpected_type = 'radiation'
                self.moon_base.alert_system = 1
        
                location = 'moon'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
        
        
            elif (random.random() < self.moon_base.impact_gardening 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(2,23)
                unexpected_type = 'impact'            
                self.moon_base.alert_system = 1
            
                location = 'moon'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
            
            elif (random.random() < self.moon_base.moonquake 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(2,23)
                unexpected_type = 'quake'            
                self.moon_base.alert_system = 1
            
                location = 'moon'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
                
            elif (random.random() < self.moon_base.regolith 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(8,12)
                unexpected_type = 'regolith'            
                self.moon_base.alert_system = 1
            
                location = 'moon'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
        
        
        # Create Unexpected Gateway Astronaut Task
        
        unexpected_tasks = [x for x in self.schedule.agents if getattr(x,'type','')=='Task' and getattr(x,'unexpected_task',0)==1 and getattr(x,'location',None)=='gateway'] 
        
        # unexpected_task_prob = 0.01
        
        if (len(unexpected_tasks) == 0):
            unexpected_time_of_day = 0
            
   
        # Check if unexpected task is triggered by chance
                    
        if self.time_of_day == 1: 
            
            if (random.random() < self.unexpected_task_prob          
            and len(unexpected_tasks) == 0):
            
                # Unexpected tasks starts randomly when the Astronauts are in the
                # lunar base
                unexpected_time_of_day = random.randint(2,23)
                unexpected_type = 'unexpected'
                self.moon_base.alert_system = 1
                
                location = 'gateway'
                # Create unexpected troubleshooting task
                task_type = 5
      
                worker_1 = get_astronaut_with_highest_skill(self, task_type, location)
                worker_2 = get_astronaut_partner(self, task_type, worker_1, location)              
           
                self.task = Task(self.agent_id, self, task_type, 
                                 worker_1.unique_id, (worker_2.unique_id if worker_2 else 0), 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
        
        
        
        # Create Unexpected Rover Task
        
        unexpected_tasks = [x for x in self.schedule.agents if getattr(x,'type','')=='Task' and getattr(x,'unexpected_task',0)==1 and getattr(x,'location',None)=='rover'] 
        
        # unexpected_task_prob = 0.01
        
        if (len(unexpected_tasks) == 0):
            unexpected_time_of_day = 0


        # Check if unexpected task is triggered by chance, radiation, impact
        # gardening, or moon quake and activate moon_base alert_system
                    
        if self.time_of_day == 5: 
            
            if (random.random() < self.unexpected_task_prob          
            and len(unexpected_tasks) == 0):
            
                # Unexpected tasks starts randomly when the Astronauts are in the
                # lunar base
                #numbers = list(range(2,23))
                #unexpected_time_of_day = random.choice(numbers)
                unexpected_time_of_day = random.randint(5,13)
                unexpected_type = 'unexpected'
                self.moon_base.alert_system = 1
                
                location = 'rover'
                # Create unexpected troubleshooting task
                task_type = 5
      
                    
                self.task = Task(self.agent_id, self, task_type, 
                                 0, 0, 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
            
            elif (random.random() < self.moon_base.radiation 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(5,13)
                unexpected_type = 'radiation'
                self.moon_base.alert_system = 1
        
                location = 'rover'
                # Create unexpected troubleshooting task
                task_type = 5
      
                        
           
                self.task = Task(self.agent_id, self, task_type, 
                                 0, 0, 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
                
        
      
        
            elif (random.random() < self.moon_base.impact_gardening 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(5,13)
                unexpected_type = 'impact'            
                self.moon_base.alert_system = 1
            
                location = 'rover'
                # Create unexpected troubleshooting task
                task_type = 5
      
         
           
                self.task = Task(self.agent_id, self, task_type, 
                                 0, 0, 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1
            
            
            elif (random.random() < self.moon_base.moonquake 
              and len(unexpected_tasks) == 0):
                unexpected_time_of_day = random.randint(5,13)
                unexpected_type = 'quake'            
                self.moon_base.alert_system = 1
            
                location = 'rover'
                # Create unexpected troubleshooting task
                task_type = 5
      
                self.task = Task(self.agent_id, self, task_type, 
                                 0, 0, 
                                 0, unexpected_time_of_day, unexpected_type, 1, 
                                 location, 0)
                self.schedule.add(self.task)
                self.agent_id += 1

        
        # Model and agents advance 1 step
        self.schedule.step()

        # Receive communications
        # self.gateway.receive_message()
        # self.moon_base.receive_message()
        
        # Produce new food for the moon base
        total_new_food = [x.new_food for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_food += sum(total_new_food)
        
        # Produce new water for the moon base
        total_new_water = [x.new_water for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_water += sum(total_new_water)
        
        # Produce new air for the moon base
        total_new_air = [x.new_air for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_air += sum(total_new_air)
        
        # Construct new infrastructure for the moon base
        total_new_infrastructure = [x.new_infrastructure for x in self.schedule.agents 
                          if x.type == 'Rover']
        self.moon_base.base_infrastructure += sum(total_new_infrastructure)
        
        
                
        # Calculate total consumed food for the moon base
        total_consumed_food = [x.consumed_food for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_food = max(self.moon_base.base_food - sum(total_consumed_food),0)
        
        
        # Calculate total consumed water for the moon base
        total_consumed_water = [x.consumed_water for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_water = max(self.moon_base.base_water - sum(total_consumed_water),0)
        
        # Calculate total consumed air for the moon base
        total_consumed_air = [x.consumed_air for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_air = max(self.moon_base.base_air - sum(total_consumed_air),0)
        
        
        # Calculate total waste for the moon base
        total_new_waste = [x.new_waste for x in self.schedule.agents 
                          if (x.type == 'Astronaut' and x.location == 'moon') 
                          or x.type == 'Rover']
        self.moon_base.base_waste += sum(total_new_waste)
        
        
        # Remove waste from the moon base
        total_removed_waste = [x.removed_waste for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_waste = max(self.moon_base.base_waste - sum(total_removed_waste),0)
        

        # Peform exploration tasks from the moon base
        total_new_exploration = [x.new_exploration for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_exploration += sum(total_new_exploration)       
        
        # Peform exploration tasks from the rover
        total_new_exploration = [x.new_exploration for x in self.schedule.agents 
                          if x.type == 'Rover' and x.location == 'rover']
        self.moon_base.base_exploration += sum(total_new_exploration)
        
        
        # Peform science tasks from the moon base
        total_new_science = [x.new_science for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_science += sum(total_new_science)
        
        # Peform assembly tasks from the moon base
        total_new_assembly = [x.new_assembly for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_assembly += sum(total_new_assembly)
        
        # Peform maintenance tasks from the moon base
        total_new_maintenance = [x.new_maintenance for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_maintenance += sum(total_new_maintenance)
        
        # Peform troubleshooting tasks from the moon base
        total_new_troubleshooting = [x.new_troubleshooting for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_troubleshooting += sum(total_new_troubleshooting)
        
        # Peform troubleshooting tasks from the rover
        total_new_troubleshooting = [x.new_troubleshooting for x in self.schedule.agents 
                          if x.type == 'Rover' and x.location == 'rover']
        self.moon_base.base_troubleshooting += sum(total_new_troubleshooting)
        
        
        # Peform mission_planning tasks from the moon base
        total_new_mission_planning = [x.new_mission_planning for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'moon']
        self.moon_base.base_mission_planning += sum(total_new_mission_planning)
        
        # Produce new food for the gateway
        total_new_food = [x.new_food for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_food += sum(total_new_food)
        
        # Produce new water for the gateway
        total_new_water = [x.new_water for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_water += sum(total_new_water)
        
        # Produce new air for the gateway
        total_new_air = [x.new_air for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_air += sum(total_new_air)
        

        # Calculate total consumed food for the gateway
        total_consumed_food = [x.consumed_food for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_food = max(self.gateway.gateway_food - sum(total_consumed_food),0)
        
        
        # Calculate total consumed water for the gateway
        total_consumed_water = [x.consumed_water for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_water = max(self.gateway.gateway_water - sum(total_consumed_water),0)
        
        # Calculate total consumed air for the gateway
        total_consumed_air = [x.consumed_air for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_air = max(self.gateway.gateway_air - sum(total_consumed_air),0)
        
        
        # Calculate total waste for the gateway
        total_new_waste = [x.new_waste for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_waste += sum(total_new_waste)
        
        
        # Remove waste from the gateway
        total_removed_waste = [x.removed_waste for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_waste = max(self.gateway.gateway_waste - sum(total_removed_waste),0)

        # Peform exploration tasks from the gateway
        total_new_exploration = [x.new_exploration for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_exploration += sum(total_new_exploration)
        
        # Peform science tasks from the gateway
        total_new_science = [x.new_science for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_science += sum(total_new_science)
        
        # Peform assembly tasks from the gateway
        total_new_assembly = [x.new_assembly for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_assembly += sum(total_new_assembly)
        
        # Peform maintenance tasks from the gateway
        total_new_maintenance = [x.new_maintenance for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_maintenance += sum(total_new_maintenance)
        
        # Peform troubleshooting tasks from the gateway
        total_new_troubleshooting = [x.new_troubleshooting for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_troubleshooting += sum(total_new_troubleshooting)
        
        
        # Peform mission_planning tasks from the gateway
        total_new_mission_planning = [x.new_mission_planning for x in self.schedule.agents 
                          if x.type == 'Astronaut' and x.location == 'gateway']
        self.gateway.gateway_mission_planning += sum(total_new_mission_planning)
        
         
        # check if agents are inside or outside the moon base
        
        base_location = self.moon_base.pos
                       
        for agent in self.schedule.agents_by_type[Astronaut].values():

            if math.sqrt((agent.pos[0] - base_location[0]) ** 2 
                         + (agent.pos[1] - base_location[1]) ** 2) <= 2:
                agent.in_base = 1
            else:
                agent.in_base = 0
            
        for agent in self.schedule.agents_by_type[Rover].values():

            if math.sqrt((agent.pos[0] - base_location[0]) ** 2 
                         + (agent.pos[1] - base_location[1]) ** 2) <= 2:
                agent.in_base = 1
            else:
                agent.in_base = 0


        # Earth shipment
        if self.num_earth_hours % self.shuttle.shipment_frequency == 0:
            
            # Check if there is a shuttle accident    
            if random.random() < self.shuttle.shuttle_accident:
                self.num_shuttle_accidents += 1
            else: 
            
                self.moon_base.base_food += self.shuttle.base_food_shipment
                self.moon_base.base_water += self.shuttle.base_water_shipment
                self.moon_base.base_air += self.shuttle.base_air_shipment
                self.moon_base.equipment_consumables += self.shuttle.base_equipment_consumables_shipment
                self.moon_base.equipment_durables += self.shuttle.base_equipment_durables_shipment
            
                self.gateway.gateway_food += self.shuttle.gateway_food_shipment
                self.gateway.gateway_water += self.shuttle.gateway_water_shipment
                self.gateway.gateway_air += self.shuttle.gateway_air_shipment
                self.gateway.equipment_consumables += self.shuttle.gateway_equipment_consumables_shipment
                self.gateway.equipment_durables += self.shuttle.gateway_equipment_durables_shipment
        
        
                self.num_earth_shipments += 1
                self.num_earth_ship_success += 1
                
        
        
        # update technology (experience) every 24 hours based on learning curve
        if self.num_earth_hours % 24 == 0:
        
            self.cumulative_tasks += 1
            self.update_technology()    
        
        
        '''
        # Astronaut transfer every 2 weeks
        if self.num_earth_hours % self.lander.transfer_frequency == 0:  
    
            # Get astronauts at the Gateway
            astronauts_at_gateway = [agent for agent in self.schedule.agents
                             if isinstance(agent, Astronaut) 
                             and agent.location == 'gateway']

            # Get astronauts at the Moon_Base
            astronauts_at_moon_base = [agent for agent in self.schedule.agents
                               if isinstance(agent, Astronaut) 
                               and agent.location == 'moon']

            # Transfer 2 astronauts from Gateway to Moon_Base (or 1 if only 1)
            if astronauts_at_gateway:
                num_to_transfer = min(2, len(astronauts_at_gateway))
                astronauts_to_base = random.sample(astronauts_at_gateway, num_to_transfer)
                for astronaut in astronauts_to_base:
                    #self.grid.remove_agent(astronaut)  # Ensure it is removed safely
                    astronaut.location = 'moon'
                    self.grid.place_agent(astronaut, self.moon_base.pos)

            # Transfer 2 astronauts from Moon_Base to Gateway (or 1 if only 1)
            if astronauts_at_moon_base:
                num_to_transfer = min(2, len(astronauts_at_moon_base))
                astronauts_to_gateway = random.sample(astronauts_at_moon_base, num_to_transfer)
                for astronaut in astronauts_to_gateway:
                    #self.grid.remove_agent(astronaut)  # Ensure it is removed safely
                    astronaut.location = 'gateway'
                    self.grid.place_agent(astronaut, self.gateway.pos)
       '''     
        
        

          
        # Astronaut moon base replacement
        if self.num_earth_hours % self.shuttle.base_replacement_frequency == 0: 
            
            
            # Check if there is a shuttle accident
            
            if random.random() < self.shuttle.shuttle_accident:
                self.num_shuttle_accidents += 1
            else:
                        
                # Get current astronauts
                moon_base_astronauts = [a for a in self.schedule.agents if isinstance(a, Astronaut) and a.location == 'moon']
            
                # Remove existing astronauts
                for astronaut in moon_base_astronauts:
                    self.grid.remove_agent(astronaut)
                    self.schedule.remove(astronaut)

            
                # Add new astronauts to the Moon Base
                for _ in range(len(moon_base_astronauts)):
                    new_astronaut = Astronaut(self.agent_id, self, self.moon_base.pos, self.moon_base, self.gateway, 'moon')
                    self.schedule.add(new_astronaut)
                    self.grid.place_agent(new_astronaut, self.moon_base.pos)
                    self.agent_id += 1
              
        
        # Astronaut gateway replacement
        if self.num_earth_hours % self.shuttle.gateway_replacement_frequency == 0: 
            
            # Check if there is a shuttle accident
            
            if random.random() < self.shuttle.shuttle_accident:
                self.num_shuttle_accidents += 1
            else:
            
                # Get current astronauts
                gateway_astronauts = [a for a in self.schedule.agents if isinstance(a, Astronaut) and a.location == 'gateway']
            
                # Remove existing astronauts
                for astronaut in gateway_astronauts:
                    self.schedule.remove(astronaut)
            
                # Add new astronauts to the Gateway
                for _ in range(len(gateway_astronauts)):
                    new_astronaut = Astronaut(self.agent_id, self, self.gateway.pos, self.moon_base, self.gateway, 'gateway')
                    self.schedule.add(new_astronaut)
                    self.agent_id += 1
        
        '''      
        # Astronaut death test
        #if self.num_earth_hours == 1464:
            #astronauts = [a for a in self.schedule.agents if isinstance(a, Astronaut)]
            #astronauts[0].physical_health = 0
        '''      
              

            
        self.datacollector.collect(self)
        
 
     
        
