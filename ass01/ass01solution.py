import sys
import os
import random
from collections import deque

parent_dir = os.path.dirname(os.getcwd())

sys.path.append(parent_dir)

from agents4e import *

TOTAL_FRUITS = 3

class Mario(Agent):
    holding = []
    killed_by = ""
    direction = Direction("right")

    def can_grab(self, thing):
        """Mario can only grab Orange, Banana and Apple"""
        return thing.__class__ in [Orange, Banana, Apple]

class Fruit(Thing):
    def __init__(self, points=0):
        self.points = points
        self.grabbed = False

class Apple(Fruit):
    def __init__(self, points=50):
        super().__init__(points)
    
    def __eq__(self, rhs):
        return rhs.__class__ == Apple

class Orange(Fruit):
    def __init__(self, points=10):
        super().__init__(points)
    
    def __eq__(self, rhs):
        return rhs.__class__ == Orange

class Banana(Fruit):
    def __init__(self, points=5):
        super().__init__(points)
    
    def __eq__(self, rhs):
        return rhs.__class__ == Banana

class EatRunEnvironment(XYEnvironment):
    def __init__(self, width=5, height=5):
        super().__init__(width, height)
        self.init_world()

    def init_world(self):
        self.add_walls()
        self.add_thing(Apple(), self.random_location_inbounds_no_obstacles(exclude=(1, 1)), True)
        self.add_thing(Orange(), self.random_location_inbounds_no_obstacles(exclude=(1, 1)), True)
        self.add_thing(Banana(), self.random_location_inbounds_no_obstacles(exclude=(1, 1)), True)

    def random_location_inbounds_no_obstacles(self, exclude=None):
        location = self.random_location_inbounds(exclude=exclude)
        # this fixes the issue of returning a location where there is already a Wall
        while self.some_things_at(location, Obstacle):
            location = self.random_location_inbounds(exclude)
        # fixes end here
        return location

    def things_near(self, location, radius=None):
        """Return all things within radius of location."""
        if radius is None:
            radius = self.perceptible_distance
        radius2 = radius * radius
        return [(thing, radius2 - distance_squared(location, thing.location), thing.location)
                for thing in self.things if distance_squared(
                location, thing.location) <= radius2]

    def execute_action(self, agent, action):
        agent.bump = False
        if action == 'TurnDown':
            agent.direction = Direction("down")
            agent.performance -= 1
        elif action == 'TurnUp':
            agent.direction = Direction("up")
            agent.performance -= 1
        if action == 'TurnRight':
            agent.direction += Direction.R
            agent.performance -= 1
        elif action == 'TurnLeft':
            agent.direction += Direction.L
            agent.performance -= 1
        elif action == 'Forward':
            agent.bump = self.move_to(agent, agent.direction.move_forward(agent.location))
        elif action == 'Release':
            if agent.holding:
                agent.holding.pop()
        elif action == 'Grab':
            things = [thing for thing in self.list_things_at(agent.location)
                      if agent.can_grab(thing) and not thing.grabbed]
            
            if things != []:
                for thing in things:
                    thing.grabbed = True
                    agent.holding.append(thing)
                    agent.performance += thing.points
                    print(f"Mario grabbed a {thing.__class__.__name__} [+{thing.points}].")

            if len(agent.holding) == TOTAL_FRUITS:
                agent.alive = False

    def get_thing_location(self, thing, tclass=Thing):
        """Get the current location of an agent."""
        x_min, y_min = self.x_start, self.y_start
        x_max, y_max = self.x_start + self.width, self.y_start + self.height

        for x in range(x_min, x_max):
            for y in range(y_min, y_max):
                location = (x, y)

                things_at_location = self.list_things_at(location, tclass)

                if thing in things_at_location:
                    return location

        return None

    def is_done(self):
        """The game is over when the Mario has grabbed all the fruits."""
        mario = [agent for agent in self.agents if isinstance(agent, Mario)]
        if len(mario):
            if mario[0].alive: # has grabbed both fruits
                return False
            else:
                print("Mario has grabbed all the fruits [+1000].")
        else:
            print("No Mario in the environment.")
        return True

    def get_world(self, show_walls=True):
        """Return the items in the world"""
        result = []
        x_start, y_start = (0, 0) if show_walls else (1, 1)

        if show_walls:
            x_end, y_end = self.width, self.height
        else:
            x_end, y_end = self.width - 1, self.height - 1

        for x in range(x_start, x_end):
            row = []
            for y in range(y_start, y_end):
                row.append(self.list_things_at((x, y)))
            result.append(row)
        return result

# row.append(self.list_things_at((x, y)))
#                 # world = [(w, w.location) for w in self.list_things_at((x, y))]
#                 row.append(row)

def RandomMarioProgram(actions):
    """An agent that chooses an action at random, ignoring all percepts.
    >>> list = ['Right', 'Left', 'Suck', 'NoOp']
    >>> program = RandomAgentProgram(list)
    >>> agent = Agent(program)
    >>> environment = TrivialVacuumEnvironment()
    >>> environment.add_thing(agent)
    >>> environment.run()
    >>> environment.status == {(1, 0): 'Clean' , (0, 0): 'Clean'}
    True
    """
    return lambda percept: random.choice(actions)

def RandomMarioAgent():
    """Randomly choose one of the actions from the vacuum environment.
    >>> agent = RandomVacuumAgent()
    >>> environment = TrivialVacuumEnvironment()
    >>> environment.add_thing(agent)
    >>> environment.run()
    >>> environment.status == {(1,0):'Clean' , (0,0) : 'Clean'}
    True
    """
    return Mario(RandomMarioProgram(['TurnUp', 'TurnDown', 'TurnRight', 'TurnLeft', 'Forward', 'Grab']))

def ReflexMarioAgent():
    """A reflex agent that always grabs a fruit if it is at the same location as a fruit.
    >>> agent = ReflexVacuumAgent()
    >>> environment = TrivialVacuumEnvironment()
    >>> environment.add_thing(agent)
    >>> environment.run()
    >>> environment.status == {(1,0):'Clean' , (0,0) : 'Clean'}
    True
    [thing for thing in self.things
                if all(x == y for x, y in zip(thing.location, location)) 
                and isinstance(thing, tclass)]

                result = [thing_percepts.get(thing.__class__, thing) for thing in self.things
                  if thing.location == location and isinstance(thing, tclass)]
    """
    def program(percept):
        fruits = [p[0] for p in percept if isinstance(p[0], Fruit) and p[1] == 1 and p[0].grabbed == False]
        if fruits:
            return 'Grab'

        return random.choice(['TurnUp', 'TurnDown', 'TurnRight', 'TurnLeft', 'Forward'])
        
    return Mario(program)

def GoalBasedMarioAgent():
    model = {
        'visited': set(),
        'safe': set([(1, 1)]),
        'unsafe': set(),
        'plan': deque()
    }

    def neighbors(loc):
        x, y = loc
        return [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
    
    def is_goal(agent):
        return len(agent.holding) == TOTAL_FRUITS
    
    def choose_safe_unvisited():
        """Pick any location that is safe but not yet visited."""
        for s in model['safe']:
            if s not in model['visited']:
                return s
        return None
    
    def program(percept):
        # stench, breeze, glitter, bump, scream = percept
        marios = [p[0] for p in percept if isinstance(p[0], Mario)]
        walls = [p[2] for p in percept if isinstance(p[0], Wall)]
        fruits = [p[0] for p in percept if isinstance(p[0], Fruit) and p[1] == 1 and p[0].grabbed == False]

        mario = marios[0]
        loc = mario.location
        direction = mario.direction

        # Update internal state
        model['visited'].add(loc)

        # If the agent sees a fruit, grab it
        if fruits:
            return 'Grab'
        
        for n in neighbors(loc):
            if n not in model['visited'] and n not in walls:
                model['safe'].add(n)
        
        if not model['plan']:
            if not is_goal(mario):
                target = choose_safe_unvisited()
                if target:
                    model['plan'] = deque(plan_path(loc, direction, target))
                else:
                    # No safe new squares → just turn right
                    return 'TurnRight'
        
        # Execute the next action in the plan
        if model['plan']:
            action = model['plan'].popleft()
            return action
        
        # Fallback
        return 'TurnRight'

    def plan_path(start, start_dir, goal):
        plan = []
        direction = start_dir

        # If goal is exactly one step ahead, go forward
        if next_location(start, direction) == goal:
            plan.append('Forward')
            return plan

        # Otherwise, turn toward the goal, then forward
        desired = direction_to(start, goal, direction)
        
        # Rotate until facing desired direction
        while direction.direction != desired.direction:
            direction = next_direction(direction)
            plan.append('TurnRight')
        
        plan.append('Forward')
        return plan
    
    def next_direction(direction):
        dir = direction.direction
        if dir == "right":
            return Direction("down")
        elif dir == "down":
            return Direction("left")
        elif dir == "left":
            return Direction("up")
        elif dir == "up":
            return Direction("right")

    def next_location(loc, direction):
        """ Return the next location if the agent moves forward. """
        x, y = loc
        dir = direction.direction
        if dir == "right":
            return (x + 1, y)
        elif dir == "left":
            return (x - 1, y)
        elif dir == "up":
            return (x, y - 1)
        elif dir == "down":
            return (x, y + 1)
        
    def direction_to(current, target, agent_direction):
        x, y = current
        tx, ty = target
        if tx > x:
            return Direction("right")
        elif tx < x:
            return Direction("left")
        elif ty < y:
            return Direction("up")
        elif ty > y:
            return Direction("down")
        # If same, return current direction
        return agent_direction
    
    return Mario(program)

def ModelBasedMarioAgent():
    model = {
        'visited': set(),
    }

    def program(percept):
        # stench, breeze, glitter, bump, scream = percept
        marios = [p[0] for p in percept if isinstance(p[0], Mario)]
        walls = [p[2] for p in percept if isinstance(p[0], Wall)]
        fruits = [p[0] for p in percept if isinstance(p[0], Fruit) and p[1] == 1 and p[0].grabbed == False]

        loc = marios[0].location
        direction = marios[0].direction

        # Update internal state
        model['visited'].add(loc)

        # If the agent sees a fruit, grab it
        if fruits:
            return 'Grab'

        # Compute next potential location if agent moves forward
        next_loc = next_location(loc, direction)
        
        # If the square seems safe (no stench/breeze)
        # and next location is unvisited → explore forward
        if next_loc != None and next_loc not in model['visited'] and next_loc not in walls:
            return 'Forward'

        # If forward is already visited or unsafe → turn to find new path
        return random.choice(['TurnUp', 'TurnDown', 'TurnRight', 'TurnLeft'])

    def next_location(loc, direction):
        """ Return the next location if the agent moves forward. """
        x, y = loc
        dir = direction.direction
        if dir == "right":
            return (x + 1, y)
        elif dir == "left":
            return (x - 1, y)
        elif dir == "up":
            return (x, y - 1)
        elif dir == "down":
            return (x, y + 1)
    
    return Mario(program)

def test_vacuum():
    env = VacuumEnvironment()
    print(len(env.things))
    print(env.thing_classes())

def test_mario_percept():
    env = EatRunEnvironment()
    # mario = RandomMarioAgent()
    mario = ModelBasedMarioAgent()
    env.add_thing(mario, (1, 1), True)

    # print(env.get_world())

    percept = env.percept(mario) # Get the agent's percept
    action = mario.program(percept) # Get the action based on the goal-based program
    print("Percept:", percept)
    print("Action:", action)
    # print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)

    # print("Mario is holding:", mario.holding)
    # print("Final Performance:", mario.performance)
    # print(env.get_world())

def test_reflex_mario():
    env = EatRunEnvironment()
    mario = ReflexMarioAgent()
    env.add_thing(mario, (1, 1), True)
    
    print(env.get_world())

    while not env.is_done():
        percept = env.percept(mario)  # Get the agent's percept
        action = mario.program(percept)  # Get the action based on the goal-based program
        # print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)
        env.execute_action(mario, action)
    
    print("Mario is holding:", mario.holding)
    print("Final Performance:", mario.performance)
    print(env.get_world())

def test_goal_mario():
    env = EatRunEnvironment()
    mario = GoalBasedMarioAgent()
    env.add_thing(mario, (1, 1), True)
    
    print(env.get_world())

    while not env.is_done():
        percept = env.percept(mario)  # Get the agent's percept
        action = mario.program(percept)  # Get the action based on the goal-based program
        # print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)
        env.execute_action(mario, action)
    
    print("Mario is holding:", mario.holding)
    print("Final Performance:", mario.performance)
    print(env.get_world())

def test_random_mario():
    env = EatRunEnvironment()
    mario = RandomMarioAgent()
    env.add_thing(mario, (1, 1), True)

    print(env.get_world())

    while not env.is_done():
        percept = env.percept(mario)  # Get the agent's percept
        action = mario.program(percept)  # Get the action based on the goal-based program
        # print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)
        env.execute_action(mario, action)
    
    print("Mario is holding:", mario.holding)
    print("Final Performance:", mario.performance)
    print(env.get_world())

def test_model_mario():
    env = EatRunEnvironment()
    mario = ModelBasedMarioAgent()
    env.add_thing(mario, (1, 1), True)

    print(env.get_world())

    # count = 30
    # while count > 0:
    #     percept = env.percept(mario)  # Get the agent's percept
    #     action = mario.program(percept)  # Get the action based on the goal-based program
    #     print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)
    #     env.execute_action(mario, action)
    #     count -= 1

    while not env.is_done():
        percept = env.percept(mario)  # Get the agent's percept
        action = mario.program(percept) # Get the action based on the goal-based program
        print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction.direction)
        env.execute_action(mario, action)
    
    print("Mario is holding:", mario.holding)
    print("Final Performance:", mario.performance)
    print(env.get_world())

def test_program():
    def agent_program(percept):
        return percept

    env = EatRunEnvironment()
    mario = Mario(agent_program)

    env.add_thing(mario, (1, 1), True)
    print(mario.location)

    env.execute_action(mario, 'Forward')
    print(env.list_things_at(mario.location))
    env.execute_action(mario, 'Grab')
    print(env.list_things_at(mario.location))

    env.execute_action(mario, 'Forward')
    print(env.list_things_at(mario.location))
    env.execute_action(mario, 'Grab')
    print(env.list_things_at(mario.location))
    print(env.is_done())

# test_program()
# test_random_mario()
# test_mario_percept()
# test_model_mario()
test_goal_mario()
# test_reflex_mario()
# test_vacuum()
