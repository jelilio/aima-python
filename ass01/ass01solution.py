import sys
import os
import random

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

    def delete_thing_now(self, thing, counter=-90):
        """Remove a thing from the environment."""
        if thing in self.things:
            print("counter: {counter}, Deleting {thing} from environment".format(thing=thing.__class__.__name__))
            self.things.remove(thing)
        else:
            name = thing.__class__.__name__
            print("counter: {counter}, Thing {name} not in environment".format(name=name))

    def execute_action(self, agent, action, counter=0):
        agent.bump = False
        if action == 'Grab':
            things = [thing for thing in self.list_things_at(agent.location)
                      if agent.can_grab(thing)]
            print(f"counter: {counter}: Things at location: {agent.location}: are {things} by agent {agent}")
            if things != []:
                thing = things[0]
                agent.performance += 100
                print(f"counter: {counter}: Mario is at location {agent.location} and sees a {thing.__class__.__name__}.")  
                self.delete_thing_now(thing, counter)
                agent.holding.append(thing)
                print(f"counter: {counter}: Mario grabbed a {thing.__class__.__name__} [+100].")
            
            if len(agent.holding) == TOTAL_FRUITS:
                agent.alive = False
                agent.performance += 1000
                print("counter: {counter}: Mario has grabbed all the fruits [+1000].")
            agent.performance -= 1
        else:
            super().execute_action(agent, action)
        
        if action != 'NoOp':
            agent.performance -= 1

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
    return Mario(RandomMarioProgram(['TurnRight', 'TurnLeft', 'Forward', 'Grab']))


def test_vacuum():
    env = VacuumEnvironment()
    print(len(env.things))
    print(env.thing_classes())

def test_random_mario():
    env = EatRunEnvironment()
    mario = RandomMarioAgent()
    env.add_thing(mario, (1, 1), True)

    print(env.get_world())

    count = 100

    while count > 0:
        percept = env.percept(mario)  # Get the agent's percept
        action = mario.program(percept)  # Get the action based on the goal-based program
        # print("Percept:", percept, "Action:", action, "Location:", mario.location, "Direction:", mario.direction)
        env.execute_action(mario, action, counter=count)
        count -= 1
    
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
test_random_mario()
# test_vacuum()
