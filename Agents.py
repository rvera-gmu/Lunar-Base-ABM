# -*- coding: utf-8 -*-
"""
Lunar Base ABM - Agents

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
 
Last Updated: 11/13/2025
"""

from mesa import Agent

import random
import math


# First agent type: Astronaut
class Astronaut(Agent):
    
    def __init__(self, unique_id, model, pos, moon_base, gateway, location):
        # Default location safeguard
        self.location = location or 'moon'

        # Pass the parameters to the parent class.
        super().__init__(unique_id, model)

        # Create the agent's attribute and set the initial values.
        self.type = 'Astronaut'
        # Physical health of Astronauts (scale 0 to 1)
        self.physical_health = 1.0
        
        # Psychological health of Astronauts (scale 0 to 1)      
        self.coping_capacity = 1.0
        self.tension = 0.0
        self.emotional_penalty = 0.0
        
        # Combined physical and psychological health of Astronauts
        self.well_being_score = 0        
        
        # Professional skills of Astronauts (scale 0 to 1)
        self.eva_skill = random.random()
        self.science_skill = random.random()
        self.engineering_skill = random.random()
        self.flightops_skill = random.random()
        
        # Personality type
        # dominant = 1, influential = 2, steady = 3, conscientious = 4
        self.personality_type = random.randint(1,4)
        
        # Set initial food, air, water, waste,
        # exploration, science, assembly, maintenance, troubleshooting, and
        # mission_planning tasking to false
        self.is_tasked_food = False
        self.is_tasked_air = False
        self.is_tasked_water = False
        self.is_tasked_waste = False
        self.is_tasked_exploration = False
        self.is_tasked_science = False
        self.is_tasked_assembly = False
        self.is_tasked_maintenance = False
        self.is_tasked_troubleshooting = False
        self.is_tasked_mission_planning = False

        # Set mobility to one square
        self.mobility = 1
        
        # Initial astronaut location is inside the moon base or gateway
        self.pos = pos
        self.moon_base = moon_base
        self.gateway = gateway
        
        # New food, water, air, and waste
        self.new_food = 0
        self.new_water = 0
        self.new_air = 0
        self.new_waste = 0
        # Waste removed
        self.removed_waste = 0
                
        # Keeps track of resources consumed
        self.consumed_food = 0
        self.consumed_water = 0
        self.consumed_air = 0
        
        # New exploration, science, assembly, maintenance, 
        # troubleshooting, and mission_planning tasks
        self.new_exploration = 0
        self.new_science = 0
        self.new_assembly = 0
        self.new_maintenance = 0
        self.new_troubleshooting = 0
        self.new_mission_planning = 0
        
        # Accumulators
        self.total_new_food = 0
        self.total_new_water = 0
        self.total_new_air = 0
        self.total_removed_waste = 0
        self.total_new_science = 0
        self.total_new_assembly = 0
        self.total_new_maintenance = 0
        self.total_new_troubleshooting = 0
        self.total_new_exploration = 0
        self.total_new_mission_planning = 0
        
        # Set Astronaut location: moon, gateway, shuttle
        # Set Astronaut inside/outside of base and inside/outside of rover
        self.in_base = 1
        self.in_rover = 0
        
        # Astronaut carrying capacity outside of base (kg)
        self.carry_capacity = 10
                
        # Flag to indicate when to return to moon base
        self.return_to_base = 0
    
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day

    # function the limits coping capacity from 0 to 1
    def clamp_coping_capacity(self):
        self.coping_capacity = max(0.0, min(1.0, self.coping_capacity))
    
    # function the limits tension from 0 to 1
    def clamp_tension(self):
        self.tension = max(0.0, min(1.0, self.tension))

    # function used to compute the affect score that affects emotional 
    # penalty in the Agent_Zero framework.
    def compute_affect(self):

        # Clamp coping and tension to [0,1]
        normalized_coping  = max(0.0, min(1.0, self.coping_capacity))
        normalized_tension = max(0.0, min(1.0, self.tension))
        
        # Affective load from coping and tension (equal weight)
        raw_affect = (1.0 - normalized_coping + normalized_tension) / 2.0
    
        return round(raw_affect, 2)
    
    # Output metric for Astronaut's well being that combines physical and
    # psychological health
    def calculate_well_being_score(self):
        # Normalize tension (high tension = bad)
        t_centered = -self.tension  # flip the sign so higher tension is worse
        t_scaled = t_centered

        # Normalize coping_capacity (high coping = good)
        c_centered = self.coping_capacity
        c_scaled = c_centered
        
        # Clamp physical health from 0 to 1
        p_scaled = max(0.0, min(1.0, self.physical_health))

        # Composite score (symmetric weights)
        score = (0.4 * p_scaled) + (0.3 * c_scaled) + (0.3 * t_scaled)
        return round(score, 3)


    # Astronaut moves randomly based on in rover (10 steps) or not in rover (1)
    # If alert_system =  1, Astronaut will return to moon base
    def move(self):        
        
        # Mobility increases if Astronaut is in rover and not in moon base
        # and not in gateway. Mobility is zero if Astronaut is in gateway
        # or shuttle
        if (self.location == 'gateway' or self.location == 'shuttle'):
            self.mobility = 0
        elif self.in_rover == 1 and self.in_base == 0:
            self.mobility = 10
        else:
            self.mobility = 1
        
        if self.return_to_base == 0:
            possible_steps = self.model.grid.get_neighborhood(
                                self.pos,
                                moore=True,
                                include_center=True,
                                radius = self.mobility)
            
            # Filter out possible steps that are outside the grid boundaries
            possible_steps = [pos for pos in possible_steps if 0 <= pos[0] 
                              < self.model.grid.width and 0 <= pos[1] 
                              < self.model.grid.height]
            
            new_position = random.choice(possible_steps)
            self.model.grid.move_agent(self, new_position)
        else:
            self.move_towards_base()
        

    # Astronaut sleep function to increase pyschological and physical health
    # Calculate well_being_score         
    def sleep(self):
        # Astronaut sleeps; applies recovery and possible sleep-deprivation penalty

        # Base recovery (existing logic)
        self.coping_capacity = min(1.0, self.coping_capacity + 0.10)
        self.physical_health = min(1.0, self.physical_health + 0.10)
        
    
        # Sleep-deprivation penalty (Jones et al., 2022)
        r = random.random()
        if r < 0.033:                # ≤4 h sleep (3.3%)
            penalty = 0.07652        
        elif r < 0.033 + 0.105:      # 4–5 h sleep (10.5%)
            penalty = 0.03765        
        elif r < 0.033 + 0.105 + 0.211:  # 5–6 h sleep (21.1%)
            penalty = 0.02633        
        else:                        # ≥6 h sleep (no penalty)
            penalty = 0.0
    
        self.coping_capacity *= (1.0 - penalty)
        self.clamp_coping_capacity()

        self.well_being_score = self.calculate_well_being_score()     
                     

    # Produce 1 unit of new food (2.39kg per person per day)
    def produce_new_food(self,pos):                       
        if self.is_tasked_food == True:
            self.new_food += 2.39 * self.model.technology_level
            # postive benefit for producing fresh IRSU food
            self.coping_capacity = min(1.0, self.coping_capacity + 0.01)
            
    # Produce 1 unit of new water (5.03kg per person per day)
    def produce_new_water(self,pos):        
        if self.is_tasked_water == True:
            self.new_water += 5.03 * self.model.technology_level

    # Produce 1 unit of new air (0.895kg per person per day)
    def produce_new_air(self,pos):        
        if self.is_tasked_air == True:
            self.new_air += 0.895 * self.model.technology_level

    # Remove 2 units of waste (4.53kg per person per day)
    def remove_waste(self):        
        if self.is_tasked_waste == True:
            self.removed_waste += 4.53 * 2 * self.model.technology_level
            
    # Perform new exploration tasks
    def perform_new_exploration(self):        
        if self.is_tasked_exploration == True:
            self.new_exploration += 1
        
    # Perform new science tasks
    def perform_new_science(self):        
        if self.is_tasked_science == True:
            self.new_science += 1
    
    # Perform new assembly tasks
    def perform_new_assembly(self):        
        if self.is_tasked_assembly == True:
            self.new_assembly += 1
    
    # Perform new maintenance tasks
    def perform_new_maintenance(self):        
        if self.is_tasked_maintenance == True:
            self.new_maintenance += 1
    
    # Perform new troubleshooting tasks
    def perform_new_troubleshooting(self):        
        if self.is_tasked_troubleshooting == True:
            self.new_troubleshooting += 1
            
    # Peform new mission_planning tasks
    def perform_new_mission_planning(self):
        if self.is_tasked_mission_planning == True:
            self.new_mission_planning += 1
    

    def consume(self):
    # Consume resources (food, water, air) and produce waste

        # Daily food: 2.39kg per person per day (3 times a day)
        daily_food = 2.39/3 
        # Daily waste: 4.53kg per person per day (3 times a day)
        daily_waste = 4.53/3
            
        # Check mooon base total, eat food, gain health
        if daily_food <= self.moon_base.base_food:
            self.consumed_food += daily_food
            self.new_waste += daily_waste
            self.physical_health = min(self.physical_health + 0.01, 1.0)
                     
        # If no food, decrease health   
        else:
            self.physical_health -= 0.02
        
        # Daily water: 5.03kg per person per day (3 times a day)
        daily_water = 5.03/3
            
        # Check mooon base total, drink water, gain health
        if daily_water <= self.moon_base.base_water:
            self.consumed_water += daily_water
            self.physical_health = min(self.physical_health + 0.01, 1.0)
                     
        # If no water, decrease health   
        else:
            self.physical_health -= 0.1
        
       
        # Daily air: 0.895kg per person per day
        daily_air = 0.895/3
            
        # Check mooon base total, breathe air, gain health
        if daily_air <= self.moon_base.base_air:
            self.consumed_air += daily_air
            self.physical_health = min(self.physical_health + 0.01, 1.0)
                     
        # If no air, decrease health   
        else:
            self.physical_health -= 0.01
    
    
    # The functions (move_towards_base, calculate_next_step, calculate distance) 
    # describe the algorithm to move the agent towards the moon base if 
    # alert_system is on
    def move_towards_target(self, target_pos, mobility):
        current_x, current_y = self.pos
        target_x, target_y = target_pos

        dx = target_x - current_x
        dy = target_y - current_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= mobility:
            new_x, new_y = target_x, target_y
        else:
            ratio = mobility / distance
            new_x = round(current_x + dx * ratio)
            new_y = round(current_y + dy * ratio)

        # Keep within grid bounds
        new_x = max(0, min(self.model.grid.width - 1, new_x))
        new_y = max(0, min(self.model.grid.height - 1, new_y))

        self.model.grid.move_agent(self, (new_x, new_y))
        
    
    def move_towards_base(self):
        self.move_towards_target(self.moon_base.pos, self.mobility)
            
    
    def calculate_next_step(self, current_pos, target_pos, distance):
        '''
        used in move_towards_base()
        '''
        # If the agent is within 5 squares, move directly into the moon base
        if distance <= 5:
            return target_pos

        # Otherwise, move one step towards the moon base
        dx = target_pos[0] - current_pos[0]
        dy = target_pos[1] - current_pos[1]
        step_x = 1 * self.mobility if dx > 0 else -1 * self.mobility if dx < 0 else 0
        step_y = 1 * self.mobility if dy > 0 else -1 * self.mobility if dy < 0 else 0
        next_pos = (current_pos[0] + step_x, current_pos[1] + step_y)
        # Adjust to stay within grid bounds
        return (max(0, min(self.model.grid.width - 1, next_pos[0])), 
                max(0, min(self.model.grid.height - 1, next_pos[1])))
    

    def calculate_distance(self, pos_a, pos_b):
        '''
        used in move_towards_base()
        '''         
        # Euclidean distance
        return math.sqrt((pos_a[0] - pos_b[0]) ** 2 + (pos_a[1] - pos_b[1]) ** 2)
    
    
    # Astronaut step function that checks alert system, decides to use rover,
    # sleep, move, produce food/water/air, consume, remove waste, perform task
    # and die based on the scheduler/time of day
    def step(self):

        class _PartnerProxy:
            def __init__(self):
                self.personality_type = None
                self.emotional_penalty = 0.0
                self.eva_skill = 0.0
                self.engineering_skill = 0.0
                self.science_skill = 0.0
                self.flightops_skill = 0.0

        # Death and bereavement
        if not getattr(self, 'is_dead', False):
            death_condition = (getattr(self, 'physical_health', 1.0) <= 0) or \
                          ((getattr(self, 'location', '') == 'moon')    and getattr(getattr(self, 'moon_base', None), 'energy', 1) <= 0) or \
                          ((getattr(self, 'location', '') == 'gateway') and getattr(getattr(self, 'gateway',   None), 'energy', 1) <= 0)
        
            if death_condition:
                try:
                    self.model.apply_bereavement_penalty(deceased_id=self.unique_id)
                except Exception:
                    pass
                self.is_dead = True
                try:
                    if getattr(self, 'location', '') == 'moon' and hasattr(self.model, 'grid'):
                        self.model.grid.remove_agent(self)
                except Exception:
                    pass
                try:
                    self.model.schedule.remove(self)
                except Exception:
                    pass
                return
                # --- Early death handling (one-shot bereavement trigger) ---
        death_condition = (
            self.physical_health <= 0.0 or
            (self.location == 'moon' and getattr(self.moon_base, 'energy', 1.0) <= 0.0) or
            (self.location == 'gateway' and getattr(self.gateway, 'energy', 1.0) <= 0.0)
        )
        if not getattr(self, 'is_dead', False) and death_condition:
            try:
                self.model.apply_bereavement_penalty(deceased_id=self.unique_id)
            except Exception:
                pass
            self.is_dead = True
            try:
                if self.location == 'moon' and hasattr(self.model, 'grid'):
                    self.model.grid.remove_agent(self)
            except Exception:
                pass
            try:
                self.model.schedule.remove(self)
            except Exception:
                pass
            return
        

        # Used for the Astronaut schedule of events
        self.time_of_day = self.model.time_of_day               
        
        # Reset daily activity counters
        self.new_waste = 0
        self.new_food = 0
        self.new_water = 0
        self.new_air = 0
        self.consumed_food = 0
        self.consumed_water = 0
        self.consumed_air = 0
        self.removed_waste = 0
        self.new_exploration = 0
        self.new_science = 0
        self.new_assembly = 0
        self.new_maintenance = 0
        self.new_troubleshooting = 0
        self.new_mission_planning = 0
        
        self.is_tasked_exploration = False
        self.is_tasked_assembly = False                    
        self.is_tasked_science = False
        self.is_tasked_maintenance = False
        self.is_tasked_troubleshooting = False
        self.is_tasked_mission_planning = False
               
        self.return_to_base = 0     
        x, y = self.pos
        
        
        # Calculate emotional penalty
        affect_score = self.compute_affect()
        # stochastic triangular distribution up to 30% performance drop
        self.emotional_penalty = random.triangular(0.0001, affect_score, affect_score)
        
        # Start of Astronaut activity schedule on the moon
        # Astronaut movement activity with location = "moon"
        if self.location == 'moon':
              
            # Check for unexpected task and perform troubleshooting if
            # necessary
            unexpected_tasks = [x for x in self.model.schedule.agents if x.type == 'Task'
                                and x.unexpected_task == 1 and x.location == 'moon'] 
            
            if (len(unexpected_tasks) > 0):    
                
                task_selection = self.random.choice(unexpected_tasks)
                
                # Skill check for performing troubleshooting activities    
                if self.model.time_of_day == task_selection.start_time:
                    
                    if task_selection.task_type == 5 and task_selection.worker_1_id == self.unique_id:
                        self.is_tasked_troubleshooting = True
                        partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                        partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                        # Coping capacity automatically decreases for unexpected events
                        self.coping_capacity = self.coping_capacity - 0.2
                        self.clamp_coping_capacity()
                        
                        # Skill check for performing non-eva troubleshooting activities
                        if (self.is_tasked_troubleshooting == True and 
                            self.engineering_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                            and task_selection.complete_flag == 0
                            and self.moon_base.equipment_consumables >= 1
                            and self.moon_base.equipment_durables >= 1):
                            self.perform_new_troubleshooting()
                            task_selection.complete_flag = 1
                            # Deactivate moon base alert system
                            self.moon_base.alert_system = 0
                            # Use up equipment consumable and durable
                            self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                            
                       
                        # Team up with partner if worker can't perform task alone
                        elif (self.is_tasked_troubleshooting == True and 
                              self.engineering_skill * (1 - self.emotional_penalty) + partner.engineering_skill  * (1 - partner.emotional_penalty)
                              >= task_selection.skill_1
                              and task_selection.complete_flag == 0
                              and self.moon_base.equipment_consumables >= 1
                              and self.moon_base.equipment_durables >= 1):
                            self.perform_new_troubleshooting()
                            task_selection.complete_flag = 1
                            # Deactivate moon base alert system
                            self.moon_base.alert_system = 0
                            # Use up equipment consumable and durable
                            self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                            
                            # Update tension and coping capacity based on partner personality type
                            if (self.personality_type == 1 and partner.personality_type == 4):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 4 and partner.personality_type == 1):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 2 and partner.personality_type == 3):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 3 and partner.personality_type == 2):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 1 and partner.personality_type == 3):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 3 and partner.personality_type == 1):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 2 and partner.personality_type == 4):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 4 and partner.personality_type == 2):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            else: 
                                #self.tension = self.tension + 0.025
                                #self.coping_capacity = self.coping_capacity - 0.005
                                self.tension = self.tension + random.uniform(0,0.05)
                                self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                                
                            self.clamp_coping_capacity()
                            self.clamp_tension()
            
            # Hour 1: Wakeup/Exercise/Personal Hygiene
            
            if self.model.time_of_day == 1:
                self.physical_health = min(self.physical_health + 0.01, 1.0)
            
            # Hour 2: Breakfast/Housecleaning 

            if self.model.time_of_day == 2:
                self.consume()
            
            # Hour 3: Mission Planning
            
            if self.model.time_of_day == 3:
                
                
                task_selection = self.random.choice([z for z in 
                                                     self.model.schedule.agents 
                                                     if z.type == 'Task'
                                                     and z.start_time == 
                                                     self.model.time_of_day
                                                     and z.unexpected_task == 0
                                                     and z.location == 'moon'])

                # Skill check for performing mission_planning activities
                if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_mission_planning = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva mission planning
                    if (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_mission_planning == True and 
                        self.flightops_skill* (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                        
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                    
                
            # Hours 4-5: Base Operations (Science/Maintenance/Troubleshooting)
                      
            if self.model.time_of_day == 4:
                      
                # Randomly select the Base Operation Activity (Assembly (2), 
                # Science(3)), Maintenance(4)), and Troubleshooting(5)))
                #  task_selection = random.random()
                                
                task_selection = self.random.choice([z for z in 
                                                  self.model.schedule.agents 
                                                  if z.type == 'Task'
                                                  and z.start_time == 
                                                  self.model.time_of_day
                                                  and z.unexpected_task == 0
                                                  and z.location == 'moon'])
                
                
                # Skill check for performing assembly activities
                if task_selection.task_type == 2 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_assembly = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva assembly activities
                    if (self.is_tasked_assembly == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_assembly()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_assembly == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.engineering_skill * (1 - partner.emotional_penalty) * self.model.technology_level  
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_assembly()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                
                
                # Skill check for performing science activities
                elif task_selection.task_type == 3 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_science = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva science activities
                    if (self.is_tasked_science == True and 
                        self.science_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_science == True and 
                        self.science_skill * (1 - self.emotional_penalty) + partner.science_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                        
                
                # Skill check for performing maintenance activities
                elif task_selection.task_type == 4 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_maintenance = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva maintenance activities
                    if (self.is_tasked_maintenance == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_maintenance == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.engineering_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                        
                        
                # Skill check for performing troubleshooting activities
                elif task_selection.task_type == 5 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_troubleshooting = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva troubleshooting activities
                    if (self.is_tasked_troubleshooting == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_troubleshooting()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_troubleshooting == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) + partner.engineering_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.moon_base.equipment_consumables >= 1
                        and self.moon_base.equipment_durables >= 1):
                        self.perform_new_troubleshooting()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
            
            # Hour 6: Lunch/Mission Planning
            
            
            if self.model.time_of_day == 6:
                
                self.consume()
            
                task_selection = self.random.choice([z for z in 
                                                     self.model.schedule.agents 
                                                     if z.type == 'Task'
                                                     and z.start_time == 
                                                     self.model.time_of_day
                                                     and z.unexpected_task == 0
                                                     and z.location == 'moon'])

                # Skill check for performing mission_planning activities
                if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_mission_planning = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva mission planning
                    if (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                        
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                        
                                    
            # Hours 7-12: EVA Operations (Exploration/Science)
            # Hour 7: Prep
            # Hour 8: Out
            # Hour 9: Out
            # Hour 10: Out
            # Hour 11: Out
            # Hout 12: Re-entry
            
                     
            # Astronaut randomly decides to take the rover when it leaves the
            # moon base during mission planning
            if (self.model.time_of_day == 7 and random.random() < 0.5):
                self.in_rover = 1
            else:
                self.in_rover = 0
        
            # Astronaut leaves the moon base from hour 8 to 11. From hours 8 to
            # 9 they are moving away from the base. From hours 10 to 11, 
            # returning to base
            
            if (self.model.time_of_day not in range(8,10)
                or self.moon_base.alert_system == 1):
                self.return_to_base = 1
             

            # Astronaut conducts movement if applicable
            
            self.move()
 
            # Astronauts conduct eva ops (exploration, science) 
            # between hours 8 to 11
            
            if self.model.time_of_day == 8:
                
                task_selection = self.random.choice([z for z in 
                                                  self.model.schedule.agents 
                                                  if z.type == 'Task'
                                                  and z.start_time == 
                                                  self.model.time_of_day
                                                  and z.unexpected_task == 0
                                                  and z.location == 'moon'])
                
                
                if task_selection.task_type == 1 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_exploration = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing eva exploration activities
                    if (self.is_tasked_exploration == True and 
                        self.eva_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_exploration()
                        task_selection.complete_flag = 1
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_exploration == True and 
                        self.eva_skill * (1 - self.emotional_penalty) + partner.eva_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_exploration()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                
                
                if task_selection.task_type == 3 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_science = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing eva science activities
                    if (self.is_tasked_science == True and 
                        self.science_skill * (1 - self.emotional_penalty) >= task_selection.skill_1 and
                        self.eva_skill * (1 - self.emotional_penalty) >= task_selection.skill_2
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_science == True and
                        self.science_skill * (1 - self.emotional_penalty) + partner.science_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1 and  
                        self.eva_skill * (1 - self.emotional_penalty) + partner.eva_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_2
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                        
                        self.clamp_coping_capacity()
                        self.clamp_tension()
            

                                                           
            # Hour 13: Dinner/Mission Debrief 
        
            
            if self.model.time_of_day == 13:
                self.consume()
                
                task_selection = self.random.choice([z for z in 
                                                     self.model.schedule.agents 
                                                     if z.type == 'Task'
                                                     and z.start_time == 
                                                     self.model.time_of_day
                                                     and z.unexpected_task == 0
                                                     and z.location == 'moon'])

                # Skill check for performing mission_planning activities
                if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_mission_planning = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva mission planning
                    if (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                                
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                                
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
            
            
            # Hour 14: Base Operation (Produce resources and remove waste)
            if self.model.time_of_day == 14:
                # Skill check for producing food
                if self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= random.random():
                    self.is_tasked_food = True
                else:
                    self.is_tasked_food == False
                
                # Skill check for producing water
                if self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= random.random():
                    self.is_tasked_water = True
                else:
                    self.is_tasked_water == False
                
                # Skill check for producing air
                if self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= random.random():
                    self.is_tasked_air = True
                else:
                    self.is_tasked_air == False
            
                self.produce_new_food(self.pos)
                self.produce_new_water(self.pos)
                self.produce_new_air(self.pos)
          
                # Skill check for removing waste
                if self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= random.random():
                    self.is_tasked_waste = True
                else:
                    self.is_tasked_waste == False
            
                self.remove_waste()

            # Hour 15: Personal Time
            # Increases coping capacity and physical health
            if self.model.time_of_day == 15:
                self.coping_capacity = self.coping_capacity + 0.01
                self.clamp_coping_capacity()
                self.physical_health = min(self.physical_health + 0.01, 1.0)
                
            # Hour 16: Exercise/Personal Hygiene
            # Increases physical health
            if self.model.time_of_day == 16:
                self.physical_health = min(self.physical_health + 0.01, 1.0)
            
            
                # Coping capacity degrades over time
                # Slope of -0.002778 is based on that long duration space missions
                # are 180 days. Coping capacity will be half at this time.
                self.coping_capacity = self.coping_capacity - 0.002778 * random.random()
                self.clamp_coping_capacity()
            
            # Hours 17-24: Sleep and check durable equipment failure                        

            if self.model.time_of_day == 17:
                self.sleep()
                
               # Equipment durables check
                if random.random() <= self.moon_base.durables_prob:  # chance of using up a durable
                    self.moon_base.equipment_durables = max(0, self.moon_base.equipment_durables - 1)
                       

        # Start of Astronaut activity schedule on the gateway
        # Astronaut movement activity with location = "gateway"
        if self.location == 'gateway':            
            
            
            # Check for unexpected task and perform troubleshooting if
            # necessary
            unexpected_tasks = [x for x in self.model.schedule.agents if x.type == 'Task'
                                and x.unexpected_task == 1 and x.location == 'gateway'] 
            
            if (len(unexpected_tasks) > 0):    
                
                task_selection = self.random.choice(unexpected_tasks)
                
                # Skill check for performing troubleshooting activities
                
                if self.model.time_of_day == task_selection.start_time:
                    
                    if task_selection.task_type == 5 and task_selection.worker_1_id == self.unique_id:
                        self.is_tasked_troubleshooting = True
                        partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                        partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                        # Coping capacity automatically decreases for unexpected events
                        self.coping_capacity = self.coping_capacity - 0.2
                        self.clamp_coping_capacity()
                        
                        # Skill check for performing non-eva troubleshooting activities
                        if (self.is_tasked_troubleshooting == True and 
                            self.engineering_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                            and task_selection.complete_flag == 0
                            and self.gateway.equipment_consumables >= 1
                            and self.gateway.equipment_durables >= 1):
                            self.perform_new_troubleshooting()
                            task_selection.complete_flag = 1
                            # Deactivate moon base alert system
                            self.moon_base.alert_system = 0
                            # Use up equipment consumable and durable
                            self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)

                        
                        # Team up with partner if worker can't perform task alone
                        elif (self.is_tasked_troubleshooting == True and 
                              self.engineering_skill * (1 - self.emotional_penalty) + partner.engineering_skill * (1 - partner.emotional_penalty) 
                              >= task_selection.skill_1
                              and task_selection.complete_flag == 0
                              and self.gateway.equipment_consumables >= 1
                              and self.gateway.equipment_durables >= 1):
                            self.perform_new_troubleshooting()
                            task_selection.complete_flag = 1
                            # Deactivate moon base alert system
                            self.moon_base.alert_system = 0
                            # Use up equipment consumable and durable
                            self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)

                            # Update tension and coping capacity based on partner personality type
                            if (self.personality_type == 1 and partner.personality_type == 4):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 4 and partner.personality_type == 1):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 2 and partner.personality_type == 3):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 3 and partner.personality_type == 2):
                                self.tension = self.tension - 0.05
                                self.coping_capacity = self.coping_capacity + 0.01
                                    
                            elif (self.personality_type == 1 and partner.personality_type == 3):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 3 and partner.personality_type == 1):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 2 and partner.personality_type == 4):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            elif (self.personality_type == 4 and partner.personality_type == 2):
                                self.tension = self.tension + 0.05
                                self.coping_capacity = self.coping_capacity - 0.01
                                    
                            else: 
                                self.tension = self.tension + random.uniform(0,0.05)
                                self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                                
                            self.clamp_coping_capacity()
                            self.clamp_tension()
            
            # Hour 1: Wakeup/Exercise/Personal Hygiene
            
            if self.model.time_of_day == 1:
                self.physical_health = min(self.physical_health + 0.01, 1.0)
            
            # Hour 2: Breakfast/Housecleaning 

            if self.model.time_of_day == 2:
                self.consume()
            
            # Hour 3: Mission Planning
            
            if self.model.time_of_day == 3:
                
                
                task_selection = self.random.choice([z for z in 
                                                     self.model.schedule.agents 
                                                     if z.type == 'Task'
                                                     and z.start_time == 
                                                     self.model.time_of_day
                                                     and z.unexpected_task == 0
                                                     and z.location == 'gateway'])

                # Skill check for performing mission_planning activities
                if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_mission_planning = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva mission planning
                    if (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                        
                        self.clamp_coping_capacity()
                        self.clamp_tension()
            
            
            # Hours 4-5: Base Operations (Science/Maintenance/Troubleshooting)
            
            
            # if self.model.time_of_day in range(4,6):
            if self.model.time_of_day == 4:
                      
                # Randomly select the Base Operation Activity (Assembly (2), 
                # Science(3)), Maintenance(4)), and Troubleshooting(5)))
                #  task_selection = random.random()
                                
                task_selection = self.random.choice([z for z in 
                                                  self.model.schedule.agents 
                                                  if z.type == 'Task'
                                                  and z.start_time == 
                                                  self.model.time_of_day
                                                  and z.unexpected_task == 0
                                                  and z.location == 'gateway'])
                
                
                # Skill check for performing assembly activities
                if task_selection.task_type == 2 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_assembly = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva assembly activities
                    if (self.is_tasked_assembly == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_assembly()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)

                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_assembly == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.engineering_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_assembly()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                
                
                
                # Skill check for performing science activities
                elif task_selection.task_type == 3 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_science = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva science activities
                    if (self.is_tasked_science == True and 
                        self.science_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                   # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_science == True and 
                        self.science_skill * (1 - self.emotional_penalty) + partner.science_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_science()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                            
                
                # Skill check for performing maintenance activities
                elif task_selection.task_type == 4 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_maintenance = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva maintenance activities
                    if (self.is_tasked_maintenance == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_maintenance == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.engineering_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)

                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                        
                # Skill check for performing troubleshooting activities
                elif task_selection.task_type == 5 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_troubleshooting = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva troubleshooting activities
                    if (self.is_tasked_troubleshooting == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_troubleshooting()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_troubleshooting == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) + partner.engineering_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_troubleshooting()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
            
            
            
            
            # Hour 6: Lunch
          
            if self.model.time_of_day == 6:
                 self.consume()
                 
                 task_selection = self.random.choice([z for z in 
                                                      self.model.schedule.agents 
                                                      if z.type == 'Task'
                                                      and z.start_time == 
                                                      self.model.time_of_day
                                                      and z.unexpected_task == 0
                                                      and z.location == 'gateway'])

                 # Skill check for performing mission_planning activities
                 if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                     self.is_tasked_mission_planning = True
                     partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                     partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                     
                     # Skill check for performing non-eva mission planning
                     if (self.is_tasked_mission_planning == True and 
                         self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                         and task_selection.complete_flag == 0):
                         self.perform_new_mission_planning()
                         task_selection.complete_flag = 1
                         
                     # Team up with partner if worker can't perform task alone
                     elif (self.is_tasked_mission_planning == True and 
                         self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level
                         and task_selection.complete_flag == 0):
                         self.perform_new_mission_planning()
                         task_selection.complete_flag = 1
                         
                         # Update tension and coping capacity based on partner personality type
                         if (self.personality_type == 1 and partner.personality_type == 4):
                             self.tension = self.tension - 0.05
                             self.coping_capacity = self.coping_capacity + 0.01
                             
                         elif (self.personality_type == 4 and partner.personality_type == 1):
                             self.tension = self.tension - 0.05
                             self.coping_capacity = self.coping_capacity + 0.01
                             
                         elif (self.personality_type == 2 and partner.personality_type == 3):
                             self.tension = self.tension - 0.05
                             self.coping_capacity = self.coping_capacity + 0.01
                             
                         elif (self.personality_type == 3 and partner.personality_type == 2):
                             self.tension = self.tension - 0.05
                             self.coping_capacity = self.coping_capacity + 0.01
                             
                         elif (self.personality_type == 1 and partner.personality_type == 3):
                             self.tension = self.tension + 0.05
                             self.coping_capacity = self.coping_capacity - 0.01
                             
                         elif (self.personality_type == 3 and partner.personality_type == 1):
                             self.tension = self.tension + 0.05
                             self.coping_capacity = self.coping_capacity - 0.01
                             
                         elif (self.personality_type == 2 and partner.personality_type == 4):
                             self.tension = self.tension + 0.05
                             self.coping_capacity = self.coping_capacity - 0.01
                             
                         elif (self.personality_type == 4 and partner.personality_type == 2):
                             self.tension = self.tension + 0.05
                             self.coping_capacity = self.coping_capacity - 0.01
                             
                         else: 
                             self.tension = self.tension + random.uniform(0,0.05)
                             self.coping_capacity = self.coping_capacity - random.uniform(0,0.01) 
                             
                         self.clamp_coping_capacity()
                         self.clamp_tension()
            
            # Hours 7-12: EVA Operations (Maintenance)
            # Hour 7: Prep
            # Hour 8: Out
            # Hour 9: Out
            # Hour 10: Out
            # Hour 11: Out
            # Hout 12: Re-entry
            

            # Astronauts conduct eva ops (maintenance) 
            # between hours 8 to 11
            
            # if self.model.time_of_day in range (8,12):
            if self.model.time_of_day == 8:
                
                task_selection = self.random.choice([z for z in 
                                                  self.model.schedule.agents 
                                                  if z.type == 'Task'
                                                  and z.start_time == 
                                                  self.model.time_of_day
                                                  and z.unexpected_task == 0
                                                  and z.location == 'gateway'])
                
                
               
                
                if task_selection.task_type == 4 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_maintenance = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing eva maintenance activities
                    if (self.is_tasked_maintenance == True and 
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1 and
                        self.eva_skill * (1 - self.emotional_penalty) >= task_selection.skill_2
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_maintenance == True and
                        self.engineering_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.engineering_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1 and  
                        self.eva_skill * (1 - self.emotional_penalty) + partner.eva_skill * (1 - partner.emotional_penalty) 
                        >= task_selection.skill_2
                        and task_selection.complete_flag == 0
                        and self.gateway.equipment_consumables >= 1
                        and self.gateway.equipment_durables >= 1):
                        self.perform_new_maintenance()
                        task_selection.complete_flag = 1
                        # Use up equipment consumable and durable
                        self.gateway.equipment_consumables = max(0,self.gateway.equipment_consumables-1)

                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                        
                        self.clamp_coping_capacity()
                        self.clamp_tension()
             
 
            # Hour 13: Dinner 
        
            if self.model.time_of_day == 13:
                self.consume()
                
                task_selection = self.random.choice([z for z in 
                                                     self.model.schedule.agents 
                                                     if z.type == 'Task'
                                                     and z.start_time == 
                                                     self.model.time_of_day
                                                     and z.unexpected_task == 0
                                                     and z.location == 'gateway'])

                # Skill check for performing mission_planning activities
                if task_selection.task_type == 6 and task_selection.worker_1_id == self.unique_id:
                    self.is_tasked_mission_planning = True
                    partner_candidates = [x for x in self.model.schedule.agents if x.type == 'Astronaut' and x.unique_id == getattr(task_selection, 'worker_2_id', 0)]
                    partner = partner_candidates[0] if partner_candidates else _PartnerProxy()
                    
                    # Skill check for performing non-eva mission planning
                    if (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                    # Team up with partner if worker can't perform task alone
                    elif (self.is_tasked_mission_planning == True and 
                        self.flightops_skill * (1 - self.emotional_penalty) * self.model.technology_level + partner.flightops_skill * (1 - partner.emotional_penalty) * self.model.technology_level 
                        >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_mission_planning()
                        task_selection.complete_flag = 1
                        
                        # Update tension and coping capacity based on partner personality type
                        if (self.personality_type == 1 and partner.personality_type == 4):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 1):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 3):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 2):
                            self.tension = self.tension - 0.05
                            self.coping_capacity = self.coping_capacity + 0.01
                            
                        elif (self.personality_type == 1 and partner.personality_type == 3):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 3 and partner.personality_type == 1):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 2 and partner.personality_type == 4):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        elif (self.personality_type == 4 and partner.personality_type == 2):
                            self.tension = self.tension + 0.05
                            self.coping_capacity = self.coping_capacity - 0.01
                            
                        else: 
                            self.tension = self.tension + random.uniform(0,0.05)
                            self.coping_capacity = self.coping_capacity - random.uniform(0,0.01)
                            
                        self.clamp_coping_capacity()
                        self.clamp_tension()
                
                

            # Hour 14: Gateway Operations (Produce resources and remove waste)
            if self.model.time_of_day == 14:
                # Skill check for producing food
                if self.engineering_skill * (1 - self.emotional_penalty)* self.model.technology_level >= random.random():
                    self.is_tasked_food = True
                else:
                    self.is_tasked_food == False
                
                # Skill check for producing water
                if self.engineering_skill * (1 - self.emotional_penalty)* self.model.technology_level >= random.random():
                    self.is_tasked_water = True
                else:
                    self.is_tasked_water == False
                
                # Skill check for producing air
                if self.engineering_skill * (1 - self.emotional_penalty)* self.model.technology_level >= random.random():
                    self.is_tasked_air = True
                else:
                    self.is_tasked_air == False
            
                self.produce_new_food(self.pos)
                self.produce_new_water(self.pos)
                self.produce_new_air(self.pos)
          

                if self.engineering_skill * (1 - self.emotional_penalty)* self.model.technology_level >= random.random():
                    self.is_tasked_waste = True
                else:
                    self.is_tasked_waste == False
            
                self.remove_waste()

            # Hour 15: Personal Time
            # Increases coping capacity and physical health
            if self.model.time_of_day == 15:
                self.coping_capacity = self.coping_capacity + 0.01
                self.clamp_coping_capacity()
                self.physical_health = min(self.physical_health + 0.01, 1.0)
                
            # Hour 16: Exercise/Personal Hygiene
            # Increases physical health
            if self.model.time_of_day == 16:
                self.physical_health = min(self.physical_health + 0.01, 1.0)
            
                # Slope of -0.002778 is based on that long duration space missions
                # are 180 days. Coping capacity will be half at this time.
                self.coping_capacity = self.coping_capacity - 0.002778 * random.random() * self.model.num_earth_days
                self.clamp_coping_capacity()
            
            # Hours 17-24: Sleep and check durable equipment failure                        

            if self.model.time_of_day == 17:
                self.sleep()
                
                # Equipment durables check
                if random.random() <= self.gateway.durables_prob:  # chance of using up a durable
                    self.gateway.equipment_durables = max(0, self.gateway.equipment_durables - 1)

        # Accumulate totals
        self.total_new_food += self.new_food
        self.total_new_water += self.new_water
        self.total_new_air += self.new_air
        self.total_removed_waste += self.removed_waste
        self.total_new_science += self.new_science
        self.total_new_assembly += self.new_assembly
        self.total_new_maintenance += self.new_maintenance
        self.total_new_troubleshooting += self.new_troubleshooting
        self.total_new_exploration += self.new_exploration
        self.total_new_mission_planning += self.new_mission_planning
        

# Second agent type: Rover (autonomous)
class Rover(Agent):
    
    def __init__(self, unique_id, model, pos, moon_base, location):
        # Pass the parameters to the parent class.
        super().__init__(unique_id, model)

        # Create the agent's attribute and set the initial values.
        self.type = 'Rover'
        self.location = location
        self.energy = 10.0
        self.mobility = 10
        self.infrastructure_skill = random.random()
        self.exploration_skill = random.random()
        self.engineering_skill = random.random()
        
        # max Rover cargo capacity (kg)
        self.cargo_capacity = 800.0
        # Initial rover location is inside the moon base
        self.pos = pos
        self.moon_base = moon_base
        
        # Location = rover is used for task assignment
        self.new_waste = 0
        # Rovers will initially be located inside the moon base
        self.in_base = 1
        
        # Flag to indicate when to return to moon base
        self.return_to_base = 0
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
        # Set initial exploration, infrastructure, and
        # troubleshooting tasking to false
        self.is_tasked_exploration = False
        self.is_tasked_infrastructure = False
        self.is_tasked_troubleshooting = False
        
        # New exploration, infrastructure, troubleshooting tasks
        self.new_exploration = 0
        self.new_infrastructure = 0
        self.new_troubleshooting = 0
        
        self.total_new_infrastructure = 0
        self.total_new_exploration = 0
        self.total_new_troubleshooting = 0
    
   
    # Creates the algorithm to move the Rover. Each move will reduce energy by 1.
    def move(self):
               
        # If Rover runs out of energy, it stops moving.
        if self.energy > 0:
        
            if self.return_to_base == 0:
                possible_steps = self.model.grid.get_neighborhood(
                                self.pos,
                                moore=True,
                                include_center=True,
                                radius = self.mobility)
                new_position = random.choice(possible_steps)
                self.model.grid.move_agent(self, new_position)
            else:
                self.move_towards_base()

            
            
    # Rover reenergize function to increase energy    
    def reenergize(self):
        self.energy = min(self.energy + 10, 100)
        
    
    # The functions (move_towards_base, calculate_next_step, calculate distance) 
    # describe the algorithm to move the agent towards the moon base
    def move_towards_target(self, target_pos, mobility):
        current_x, current_y = self.pos
        target_x, target_y = target_pos

        dx = target_x - current_x
        dy = target_y - current_y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= mobility:
            new_x, new_y = target_x, target_y
        else:
            ratio = mobility / distance
            new_x = round(current_x + dx * ratio)
            new_y = round(current_y + dy * ratio)

        # Keep within grid bounds
        new_x = max(0, min(self.model.grid.width - 1, new_x))
        new_y = max(0, min(self.model.grid.height - 1, new_y))

        self.model.grid.move_agent(self, (new_x, new_y))
        
    
    def move_towards_base(self):
        self.move_towards_target(self.moon_base.pos, self.mobility)
            
    
    def calculate_next_step(self, current_pos, target_pos, distance):
        '''
        used in move_towards_base()
        '''
        # If the agent is within 5 squares, move directly into the moon base
        if distance <= 5:
            return target_pos

        # Otherwise, move one step towards the moon base
        dx = target_pos[0] - current_pos[0]
        dy = target_pos[1] - current_pos[1]
        step_x = 1 * self.mobility if dx > 0 else -1 * self.mobility if dx < 0 else 0
        step_y = 1 * self.mobility if dy > 0 else -1 * self.mobility if dy < 0 else 0
        next_pos = (current_pos[0] + step_x, current_pos[1] + step_y)
        
        
        # Adjust to stay within grid bounds
        return (max(0, min(self.model.grid.width - 1, next_pos[0])), 
                max(0, min(self.model.grid.height - 1, next_pos[1])))



    def calculate_distance(self, pos_a, pos_b):
        '''
        used in move_towards_base()
        '''         
        # Euclidean distance
        return math.sqrt((pos_a[0] - pos_b[0]) ** 2 + (pos_a[1] - pos_b[1]) ** 2)
    
    
    # Perform new exploration tasks
    def perform_new_exploration(self):        
        if self.is_tasked_exploration == True:
            self.new_exploration += 1
            self.total_new_exploration += 1
       
    
    # Perform new infrastructure tasks
    def perform_new_infrastructure(self):        
        if self.is_tasked_infrastructure == True:
            self.new_infrastructure += 1
            self.total_new_infrastructure += 1
            
    # Perform new infrastructure tasks
    def perform_new_troubleshooting(self):        
        if self.is_tasked_troubleshooting == True:
            self.new_troubleshooting += 1
            self.total_new_troubleshooting += 1
            
            
    
    # Rover step function that  moves, and reenergizes based on the scheduler
    def step(self):
        
        # Used for the Rover schedule of events
        self.time_of_day = self.model.time_of_day
        
        
        self.is_tasked_exploration = False
        self.is_tasked_infrastructure = False
        self.is_tasked_troubleshooting = False
        
        # Reset daily activity counters
        self.new_exploration = 0
        self.new_infrastructure = 0
        self.new_troubleshooting = 0
    
        self.new_waste = 0
        self.return_to_base = 0
        
        x, y = self.pos
              
        
        # Rover leaves the moon base from hour 5 to 12. From hours 5 to
        # 8 they are moving away from the base. From hours 9 to 12, 
        # returning to base
        
        
        if self.model.time_of_day not in range(5,9):
                self.return_to_base = 1
    
                
        # Autonomous rover does not need an Astronaut to operate the vehicle
        
        self.move()
        
        
        
        # Check for unexpected task and perform troubleshooting if
        # necessary
        unexpected_tasks = [x for x in self.model.schedule.agents if x.type == 'Task'
                            and x.unexpected_task == 1 and x.location == 'rover'] 
        
        if (len(unexpected_tasks) > 0):    
            
            task_selection = self.random.choice(unexpected_tasks)
            
            # Skill check for performing troubleshooting activities
            
            if self.model.time_of_day == task_selection.start_time:
                
                if task_selection.task_type == 5:
                    self.is_tasked_troubleshooting = True
                    
                    # Skill check for performing troubleshooting activities
                    if (self.is_tasked_troubleshooting == True and 
                        self.engineering_skill >= task_selection.skill_1
                        and task_selection.complete_flag == 0):
                        self.perform_new_troubleshooting()
                        task_selection.complete_flag = 1
                        # Deactivate moon base alert system
                        self.moon_base.alert_system = 0
                    
                    # Scenario option to remove rovers if cannot be fixed
                    # If rover cannot be fixed, remove from moon surface
                    # else:
                    #    self.model.grid.remove_agent(self)
                    #    self.model.schedule.remove(self)
                    
               
        
        # if self.model.time_of_day in range (5,13):
        if self.model.time_of_day == 5:
            
                tasks = [z for z in self.model.schedule.agents 
                                  if z.type == 'Task'
                                  and z.start_time == self.model.time_of_day
                                  and z.unexpected_task == 0
                                  and z.location == 'rover'
                                  and z.worker_1_id == 0]
                
                if tasks:
                
                    task_selection = self.random.choice(tasks)
                    task_selection.worker_1_id = self.unique_id
                
                
                    if task_selection.task_type == 1:
                        self.is_tasked_exploration = True
                    
                        # Skill check for performing exploration activities
                        if (self.is_tasked_exploration == True and 
                            self.exploration_skill >= task_selection.skill_1
                            and task_selection.complete_flag == 0):
                            self.perform_new_exploration()
                            task_selection.complete_flag = 1
                    
                    if task_selection.task_type == 7:
                        self.is_tasked_infrastructure = True
                    
                        # Skill check for performing infrastructure activities
                        if (self.is_tasked_infrastructure == True and 
                            self.infrastructure_skill >= task_selection.skill_1
                            and task_selection.complete_flag == 0
                            and self.moon_base.equipment_consumables >= 1
                            and self.moon_base.equipment_durables >= 1):
                            self.perform_new_infrastructure()
                            task_selection.complete_flag = 1
                            # Use up equipment consumable and durable
                            self.moon_base.equipment_consumables = max(0,self.moon_base.equipment_consumables - 1)
               

        
        # Rover moves between hours 7 to 12
        if self.model.time_of_day in range(5,13):
            self.energy -= 1
            self.new_waste += 1
            
        
        # Reenergize every 24 hours at hour 15
        if self.model.time_of_day == 15:
             self.reenergize()
        
        

# Moon_Surface class

class Moon_Surface (Agent):

    def __init__(self, unique_id, model, pos):
        super().__init__(unique_id, model)
        
        # Create the agent's attribute and set the initial values.
        self.type = 'Moon_Surface'
        self.pos = pos
                 
        # Initial Moon Base Variables (overwritten by user input)
        self.radiation = 0.001 # occurence probability 
        self.solar_wind = 0.001 # occurence probability 
        self.impact_gardening = 0.001 # occurence probability 
        self.regolith = 0.001 # occurence probability
        self.temperature = random.random() # measurement value
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
    def step(self):
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        


# Moon_Base class
class Moon_Base (Agent):
    
    def __init__(self, unique_id, model, pos, base_A, R):
        super().__init__(unique_id, model)

        # Create the agent's attribute and set the initial values.
        self.type = 'Moon_Base'
        # moon base location
        self.pos = pos
        # base_A and R is the number of astronauts and rovers in the Moon_Base        

        # Starting value for energy available (kWh)
        self.energy = 6000.0
        
        # Starting value for moon base air = 6 month supply 
        # Daily air: 0.895kg per person per day
        self.base_air = 180 * base_A * 0.895
        # Starting value for moon base water = 6 month supply
        # Daily water: 5.03kg per person per day
        self.base_water = 180 * base_A * 5.03 
        # Starting value for moon base food = 6 month supply
        # Daily food: 2.39kg per person per day
        self.base_food = 180 * base_A * 2.39
        # Set initial waste and amounts
        self.base_waste = 0
        
        self.equipment_consumables = 100  # starting stockpile
        self.equipment_durables = 20      # durable items (e.g., tools)
        self.durables_prob = 0.01 # probability of using up a durable
        
        
        # Set initial exploration, science, assembly, maintenance, and
        # troubleshooting, mission_planning tasks, and infrastructure
        self.base_exploration = 0
        self.base_science = 0
        self.base_assembly = 0
        self.base_maintenance = 0
        self.base_troubleshooting = 0
        self.base_mission_planning = 0
        
        self.base_infrastructure = 0
       
        # Set initial base alert system to 0
        self.alert_system = 0
               
          
        
        # Initial Moon Base Variables (overwritten by user input)
        self.radiation = 0.001 # occurence probability 
        self.solar_wind = 0.001 # occurence probability 
        self.impact_gardening = 0.001 # occurence probability 
        self.regolith = 0.001 # occurence probability
        self.moonquake = 0.001 # occurence probability 
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
        # Communications queue
        self.messages = []
                       

    def send_message(self, message, recipient):
        recipient.messages.append(message)

    def receive_message(self):
        while self.messages:
            message = self.messages.pop(0)
            print(f'Moon_Base received: {message}') # Example action on message

    
    def step(self):
                
        self.time_of_day = self.model.time_of_day
        
        # Daily energy consumption every 24 hours at hour 12
        if self.model.time_of_day == 12:
             self.energy -= 2400
        
        # Solar reenergize every 24 hours at hour 23
        if self.model.time_of_day == 23:
             self.energy = min(self.energy + 2400, 6000)
        


# Gateway class
class Gateway (Agent):
    
    def __init__(self, unique_id, model, pos, gateway_A):
        super().__init__(unique_id, model)

        # gateway_A is the number of Astronauts in the Gateway
        # Create the agent's attribute and set the initial values.
        self.type = 'Gateway'
        # Gateway location
        self.pos = pos
        # Starting value for energy available (kWh)
        self.energy = 4500.0
        # Starting value for gateway air = 6 month supply
        # Daily air: 0.895kg per person per day
        self.gateway_air = 180 * gateway_A * 0.895
        # Starting value for gateway water = 1 month supply
        # Daily water: 5.03kg per person per day
        self.gateway_water = 180 * gateway_A * 5.03
        # Starting value for gateway food = 1 month supply
        # Daily food: 2.39kg per person per day
        self.gateway_food = 180 * gateway_A * 2.39
        # Set initial waste amount
        self.gateway_waste = 0
        
        self.equipment_consumables = 25  # starting stockpile
        self.equipment_durables = 5      # durable items (e.g., tools)
        self.durables_prob = 0.01 # probability of using up a durable
        
        # Set initial exploration, science, assembly, maintenance,
        # troubleshooting, and mission_planning tasks
        self.gateway_exploration = 0
        self.gateway_science = 0
        self.gateway_assembly = 0
        self.gateway_maintenance = 0
        self.gateway_troubleshooting = 0
        self.gateway_mission_planning = 0
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
        # Communications queue
        self.messages = []
        
    def send_message(self, message, recipient):
        recipient.messages.append(message)

    def receive_message(self):
        while self.messages:
            message = self.messages.pop(0)
            print(f'Gateway received: {message}') # Example action on message
    
    
    def step(self):
                
        self.time_of_day = self.model.time_of_day
        
        # Daily energy consumption every 24 hours at hour 12
        if self.model.time_of_day == 12:
             self.energy -= 480
        
        # Solar reenergize every 24 hours at hour 23
        if self.model.time_of_day == 23:
             self.energy = min(self.energy + 480, 4500)


# Shuttle class
class Shuttle (Agent):
    
    def __init__(self, unique_id, model, gateway_A, base_A):
        super().__init__(unique_id, model)

        # Create the agent's attribute and set the initial values.
        self.type = 'Shuttle'
        # Starting value for energy available
        self.energy = 100
        
        
        # Set amount of food, air, water received in each shipment from Earth; 
        # Shipment amount = 1 day worth of resources * 1 month = 30 units 
        # Daily food: 2.39kg per person per day
        # Daily air: 0.895kg per person per day
        # Daily water: 5.03kg per person per day
        
        self.gateway_food_shipment =  30 * gateway_A * 2.39
        self.gateway_air_shipment =  30 * gateway_A * 0.895
        self.gateway_water_shipment =  30 * gateway_A * 5.03
        self.gateway_equipment_consumables_shipment = 25
        self.gateway_equipment_durables_shipment = 5
        
        self.base_food_shipment =  30 * base_A * 2.39
        self.base_air_shipment =  30 * base_A * 0.895
        self.base_water_shipment =  30 * base_A * 5.03
        self.base_equipment_consumables_shipment = 100
        self.base_equipment_durables_shipment = 20
               
        # Frequency of earth-to-mars shipments (Earth hours)
        # Earth shipment every 2 months or 1440 hours
        self.shipment_frequency = 1440
        
        # Astronaut replacement to moon base every 2 months or 1440 hours
        self.base_replacement_frequency = 1440    
        
        # Astronaut replacement to moon base every 2 months or 1440 hours
        self.gateway_replacement_frequency = 1440 
    
        
        # Probability of shuttle accident
        self.shuttle_accident = 0.01
                
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
        
    def step(self):
                    
        self.time_of_day = self.model.time_of_day
        

# Task activity class

class Task (Agent):
    """
    Task:
    - contains primary and secondary professional skill requirements
    
    """
    
  
    def __init__(self, unique_id, model, task_type, worker_1_id, worker_2_id,
                 complete_flag, start_time, unexpected_type, unexpected_task,
                 location, task_assigned):
        super().__init__(unique_id, model)
        
        
        # Create the agent's attribute and set the initial values.
        self.type = 'Task'
        # Ensure required attributes exist
        self.location = location
        self.unexpected_task = unexpected_task
        self.unexpected_type = unexpected_type
        self.start_time = start_time
        self.complete_flag = complete_flag
        self.task_assigned = task_assigned

        
        # Randomly select the task activity (Exploration (1), Assembly (2), 
        # Science(3), Maintenance(4), Troubleshooting(5), Mission
        # Planning (6), and Infrastructure (7)))
        self.task_type = task_type
        
        self.worker_1_id = worker_1_id
        self.worker_2_id = worker_2_id
                       
        # Professional skill requirements (scale 0 to 1)
        self.skill_1 = random.random()
        self.skill_2 = random.random()
        
        # Set complete flag to 0 for new task
        self.complete_flag = 0

        # Set start time of task
        self.start_time = start_time


        # Identify what type of unexpected task: normal, unexpected, radiation, 
        # impact, quake
        self.unexpected_type = unexpected_type

        # Identify if unexpected task
        self.unexpected_task = unexpected_task  
        
        # Identify if agent is on the moon, gateway, or rover
                # Identify if task is assigned
        self.task_assigned = 0
        
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
    def step(self):
   
        self.time_of_day = self.model.time_of_day

        # Remove tasks in the following hour
        if self.start_time == 24:
            if self.time_of_day == 1:
                self.model.schedule.remove(self)
        else:
            if self.time_of_day == self.start_time + 1:
                self.model.schedule.remove(self)

        
# Moon Lander class
class Moon_Lander (Agent):
    
    def __init__(self, unique_id, model, gateway_A, base_A):
        # Ensure Task has a 'location' attribute
        if not hasattr(self, 'location'):
            try:
                self.location = location  # if parameter exists
            except NameError:
                self.location = 'moon'  # safe default

        super().__init__(unique_id, model)

        # Create the agent's attribute and set the initial values.
        self.type = 'Moon_Lander'
        # Starting value for energy available
        self.energy = 100
        
        # Frequency of Gateway to Moon_Base astronaut transfers (Earth hours)
        # Astronaut transfer every 2 weeks or 336 hours
        self.transfer_frequency = 0      
        
               
        # Used for the datacollector
        self.time_of_day = self.model.time_of_day
        
        
    def step(self):
                    
        self.time_of_day = self.model.time_of_day
        
