# actions.py
# VERSION 8.0 - FINAL
# This version uses the robust "all-in-one" pattern. Actions handle their
# entire turn, including dispatching all necessary messages. They do NOT
# return SlotSet events, as this is now handled automatically by the domain.

from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

class ActionGetCulturalInfo(Action):
    """Gets cultural info and proactively suggests Erasmus."""
    def name(self) -> Text:
        return "action_get_cultural_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        country = tracker.get_slot("country")
        
        cultural_db = {
            "spain": "In Spain, it's common to have a long lunch break...",
            "germany": "In Germany, punctuality is highly valued...",
            "italy": "In Italy, hand gestures are a rich part of communication..."
        }
        
        proactive_suggestion_text = (
            "Since we're talking about it, are you interested in Erasmus opportunities there?"
        )

        if country and country.lower() in cultural_db:
            info = cultural_db[country.lower()]
            dispatcher.utter_message(text=f"Here's a fun fact about {country.capitalize()}: {info}")
            dispatcher.utter_message(text=proactive_suggestion_text)
        else:
            dispatcher.utter_message(text=f"I can share cultural facts about Spain, Germany, and Italy. Which country are you curious about?")

        return []

class ActionFindUniversity(Action):
    """Gets and utters a list of universities."""
    def name(self) -> Text:
        return "action_find_university"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        country = tracker.get_slot("country")
        university_db = {
            "spain": "Some great universities in Spain are the University of Barcelona and Complutense University of Madrid.",
            "germany": "In Germany, you could consider Humboldt University of Berlin or Technical University of Munich.",
            "france": "In France, Sorbonne University and Sciences Po are very popular choices."
        }
        if country and country.lower() in university_db:
            info = university_db[country.lower()]
            dispatcher.utter_message(text=info)
        else:
            dispatcher.utter_message(text=f"I can look up universities in many countries. Which country are you interested in?")
        
        return []

class ActionGetCostOfLiving(Action):
    """Gets and utters cost of living data."""
    def name(self) -> Text:
        return "action_get_cost_of_living"
    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        country = tracker.get_slot("country")
        cost_of_living_db = { "spain": "€600-€1000", "germany": "€850-€1200", "france": "€900-€1300" }
        if country and country.lower() in cost_of_living_db:
            cost = cost_of_living_db[country.lower()]
            dispatcher.utter_message(text=f"The estimated monthly cost of living for a student in {country.capitalize()} is about {cost}.")
        else:
            dispatcher.utter_message(text=f"I can get the cost of living for many countries. Which one are you interested in?")
        
        return []
