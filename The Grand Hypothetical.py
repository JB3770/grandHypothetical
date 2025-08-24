# TODO: Make locations list, locations, and groups

import random
import math
class Group:
    def __init__(self,name,power,defense,numbers,peaceVal,movVal,percentMale,hunger,craftiness,location,resources,food,morale,inventory,temperature):
        self.name = name
        self.power = power
        self.defense = defense
        self.numbers = numbers
        self.peaceVal = peaceVal
        self.movVal = movVal
        self.percentMale = percentMale
        self.hunger = hunger
        self.craftiness = craftiness
        self.location = location
        self.resources = resources
        self.food = food
        self.morale = morale
        self.inventory = inventory
        self.temperature = temperature
    def __str__(self):
        return f"Group: {self.name}\nPower: {self.power}\nDefense: {self.defense} \nNumbers: {self.numbers} \nHunger: {self.hunger} \nMorale: {self.morale} \nLocation: {self.location} \nInventory: {self.inventory} \nTemperature: {self.temperature}"
class Location:
    def __init__(self,name,food,resources,indoor,groupsIn,strategicValue):
        self.name = name
        self.food = food
        self.resources = resources
        self.indoor = indoor
        self.groupsIn = groupsIn
        self.strategicValue = strategicValue
    def __str__(self):
        return f"Location: {self.name} \nFoodStrength: {self.food} \nResourceStrength: {self.resources} \nIndoor: {self.indoor} \nStrategy Value: {self.strategicValue}"
class Item:
    def __init__(self,name,power,defense,cost,metal,craftable):
        self.name = name
        self.power = power
        self.defense = defense
        self.cost = cost
        self.metal = metal
        self.craftable = craftable

CANNIBALISM_BONUS = 5
SAVING_CONSTANT = 1
DAMAGE_SCALAR = 1
MORALE_DAMAGE_SCALAR = 1
HAPPINESS_SCALAR = 1
MORALE_EATING_SCALAR = 1
CLEAR_WEATHER_BONUS = 1

month = 1
day = 1

uselessStick = Item("Useless Stick",0,0,0,False)
club = Item("Club",5,0,10,False)
armorLv1 = Item("Armor 1",0,5,10,False)


def getLocationAppeal(location, group): 
    locationStrength = 0
    locationAppeal = 0 
    for g in location.groupsIn:
        if g != group:
            groupStrength = g.power * g.defense * g.numbers
            locationStrength += groupStrength
    
    locationAppeal -= locationStrength
    locationAppeal += location.resources  
    locationAppeal += location.food  
    return locationAppeal

def moveToWhere(group):
    locationDict = {}
    for location in locations:
        locationAppeal = getLocationAppeal(location,group)
        locationDict[location] = locationAppeal 
    maxKey = max(locationDict, key=locationDict.get)# Find the best place to move using a dictionary
    appeal = locationDict[maxKey]
    appeal *= group.movVal # Scale with group tendency to move
    appeal += .1 * group.morale ** 2 # If morale is negative, more likely to move (unhappy in current place), if positive, more likely to move (imperialism)
    if (random.randint(0,500) > appeal): # Change 500 to constant when doable
        return group.location
    else:
        return maxKey

def moveGroup(group):
    moveTo = moveToWhere(group)
    group.location.groupsIn.remove(group)
    moveTo.groupsIn.append(group)
    group.location = moveTo

def shouldPeace(group,group2):
    if (((group.peaceVal + group2.peaceVal) * 100) >= random.randint(0,100)):
        return True
    else:
        return False

def battle(group,group2):
    damage = group.power - group2.defense
    damage2 = group2.power - group.defense
    if (damage < 0):
        damage = 0
    if (damage2 < 0):
        damage2 = 0
    damage *= DAMAGE_SCALAR
    damage2 *= DAMAGE_SCALAR
    if (random.randint(0,50) == 49):
        damage *= 3.770
    if (random.randint(0,50) == 49):
        damage2 *= 3.770
    damage2 = round(damage2)
    damage = round(damage)
    group.numbers -= damage2
    group2.numbers -= damage
    group.morale -= damage2 * MORALE_DAMAGE_SCALAR
    group2.morale -= damage * MORALE_DAMAGE_SCALAR
    group.morale += damage * MORALE_DAMAGE_SCALAR
    group2.morale += damage2 * MORALE_DAMAGE_SCALAR
    if (group.numbers <= 0):
        group2.food += group.food + CANNIBALISM_BONUS
        group2.resources += group.resources
        killGroup(group,True)
    if (group2.numbers <= 0):
        group.food += group2.food + CANNIBALISM_BONUS
        group.resources += group2.resources
        killGroup(group,True)

def manageMorale(group):
    group.morale += math.sqrt(group.food - group.hunger)
    group.morale += math.sqrt(group.resources)
    group.morale += group.peaceValue * HAPPINESS_SCALAR

def eat(group):
    if (group.food >= group.hunger):
        group.food -= group.hunger
        group.hunger = 0
    else:
        group.hunger -= group.food
        group.food = 0
        if (group.hunger != 0):
            group.numbers -= 1

def forage(group):
    change = group.numbers * group.craftiness
    if (change >= group.location.resources):
        group.resources += group.location.resources
        group.location.resources = 0
    else:
        group.location.resources -= change
        group.resources += change
        
    change = group.numbers * math.sqrt(group.craftiness)
    if (change >= group.location.food):
        group.food += group.location.food
        group.location.food = 0
    else:
        group.location.food -= change
        group.food += change

def manageHunger(group): # This math goes on the assumption that teenage boys eat 3200 calories and girls eat 2400, 2400 is treated as one "unit" of hunger
    numMale = round(group.percentMale * group.numbers,0)
    numFemale = round((1 - group.percentMale) * group.numbers,0)
    group.hunger += numMale * 1.33 + numFemale
    group.hunger = group.hunger + math.sqrt(abs(group.morale * MORALE_EATING_SCALAR))

def killGroup(group,isBattle):
    group.location.groupsIn.remove(group)
    groups.remove(group)
    if (not isBattle):
        group.location.food += group.food + CANNIBALISM_BONUS
        group.location.resources += group.resources

def findBiggestItem(group):
    for i in range(len(items) - 1):
        if (items[i].cost > group.resources):
            savingTo = i
            biggestItem = i - 1
    return [savingTo,biggestItem]

def shouldSave(group):
    bigItem = items[findBiggestItem(group)[0]]
    littleItem = items[findBiggestItem(group)[1]]
    if (bigItem.cost - group.resources <= group.morale * group.craftiness * SAVING_CONSTANT * (bigItem.power + bigItem.defense - (littleItem.power + littleItem.defense)):
        return True
    else:
        return False

def craft(group):
    craftedItem = items[findBiggestItem(group)[1]]
    group.resources -= craftedItem.cost
    group.power += craftedItem.power
    group.defense += craftedItem.defense

def weatherEffects(group):
    if (weather == "Clear"):
        group.morale += CLEAR_WEATHER_BONUS
        group.temperature += TEMPERATURE_CHANGE
    elif (weather == "Rain"):
        group.morale -= CLEAR_WEATHER_BONUS
        group.temperature -= TEMPERATURE_CHANGE
        group.food -= 1
        group.defense -= 1
    elif (weather == "Storm"):
        group.morale -= CLEAR_WEATHER_BONUS
        group.food -= 2
        group.defense -= 2
        group.temperature -= TEMPERATURE_CHANGE
        strikeChance = getStrikeChance(group)
        if (random.randint(1,100) < strikeChance):
            group.numbers -= 1
    elif (weather == "Snow"):
        group.morale -= CLEAR_WEATHER_BONUS ** 1.5
        group.defense -= 2
        group.temperature -= TEMPERATURE_CHANGE ** 2
    elif (weather == "Tornado"):
        group.morale -= CLEAR_WEATHER_BONUS ** 1.5
        group.defense -= 3
        group.temperature -= TEMPERATURE_CHANGE
        strikeChance = getStrikeChance(group)
        if (random.randint(1,50) < strikeChance):
            group.numbers -= 1
    elif (weather == "Hot"):
        group.morale -= CLEAR_WEATHER_BONUS ** 1.5
        group.temperature += TEMPERATURE_CHANGE ** 2
        
def getStrikeChance(group):
    strikeChance = 1
    for i in range(len(group.inventory)):
        if (group.inventory[i].metal):
            strikeChance += 1
    return strikeChance       

def manageTemperature(group):
    if (not group.location.indoor):
        if ((month >= 1 and month < 3) or month >= 10):
            group.temperature = (30 + random.randint(-10,10) + group.temperature) / 2
        elif ((month >= 3 and month < 6) or month == 9):
            group.temperature = (60 + random.randint(-10,10) + group.temperature) / 2
        else:
            group.temperature = (90 + random.randint(-10,10) + group.temperature) / 2
    else:
        if (weather == "Hot"):
            group.temperature += TEMPERATURE_CHANGE ** 2.5

def tempEffects(group):
    if (group.temperature >= 95):
        group.power -= 1
        group.defense -= 1
        group.hunger += 5
        if (group.temperature > 98):
            group.power -= 1
            group.defense -= 1
            group.hunger += 5
            group.numbers -= 1
    elif (group.temperature <= 10):
        group.power -= 1
        group.defense -= 1
        group.hunger += 5
        if (group.temperature < 4):
            group.power -= 1
            group.defense -= 1
            group.hunger += 5
            group.numbers -= 1

def getSeason():
    if (month < 3 or month == 12):
        return "Winter"
    elif (3 <= month and month > 6):
        return "Spring"
    elif (6 <= month and month < 9):
        return "Summer"
    elif (month >= 9):
        return "Autumn"
    else:
        return "Hell"

def getWeather(season):
    rand = random.randint(1,100)
    if (season == "Winter"):
        if (rand >= 50):
            return "Snow"
        elif (rand >= 10):
            return "Clear"
        elif (rand >= 5):
            return "Rain"
        elif (rand > 1):
            return "Storm"
        else:
            return "Hot"
    elif (season == "Spring"):
        if (rand >= 80):
            return "Snow"
        elif (rand >= 50):
            return "Clear"
        elif (rand >= 30):
            return "Rain"
        elif (rand >= 10):
            return "Storm"
        elif (rand >= 2):
            return "Hot"
        else:
            return "Tornado"
    elif (season == "Summer"):
        if (rand >= 50):
            return "Hot"
        elif (rand >= 20):
            return "Clear"
        elif (rand >= 10):
            return "Rain"
        elif (rand >= 3):
            return "Storm"
        elif (rand == 2):
            return "Tornado"
        else:
            return "Snow"
    elif (season == "Autumn"):
        if (rand >= 60):
            return "Clear"
        elif (rand >= 40):
            return "Hot"
        elif (rand >= 25):
            return "Rain"
        elif (rand >= 15):
            return "Storm"
        else:
            return "Snow"
    else:
        return "Hot"

def tick(locations):
    for location in locations:
        for group in location.groupsIn[:]:
            moveGroup(group)
            
    for location in locations:
        if (len(location.groupsIn) >= 2):
            for i in range(len(location.groupsIn)):
                for j in range(i + 1, len(location.groupsIn)):
                    if (not(shouldPeace(location.groupsIn[i],location.groupsIn[j]))):
                        battle(location.groupsIn[i],location.groupsIn[j])
            for group in location.groupsIn:
                if (not group.location.indoor):
                    weatherEffects(group)
                manageTemperature(group)
                tempEffects(group)
                forage(group)
                eat(group)
                manageMorale(group)
                manageHunger(group)
                if (not shouldSave(group)):
                    craft(group)
                if (group.numbers < 1):
                    killGroup(group,False)
                    

while (len(groups) >= 2):
    tick(locations)
    day += .25
    if (day % 1 == 0):
        getWeather(getSeason(month))
    if (day == 31):
        month += 1
        if (month == 13):
            month = 1
        day = 1

        
                        
    





       

    
