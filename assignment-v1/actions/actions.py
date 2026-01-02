import json
import os
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


# Helper function to load data from the 'data' directory
def load_json_data(file_name: Text) -> Dict:
    """Loads data from a JSON file located in the 'data' directory."""
    # This assumes your 'actions' and 'data' directories are siblings in the project root
    base_dir = os.path.dirname(os.path.dirname(__file__))
    file_path = os.path.join(base_dir, "data", file_name)
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {file_name}: {e}")
        return {}


class ActionGetCountryInfo(Action):
    def name(self) -> Text:
        return "action_get_country_info"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        country = tracker.get_slot("country")
        country_info_db = load_json_data("country_info.json")

        if not country:
            dispatcher.utter_message(
                text="Please specify which country you'd like to know about. I can provide information about Germany, Spain, France, Italy, and many more!"
            )
            return []

        country_key = country.lower()

        if country_key in country_info_db:
            info = country_info_db[country_key]
            message = f"""
🌍 **{info.get('name', country.title())}** 🌍

📍 **Capital:** {info.get('capital', 'N/A')}
🗣️ **Language:** {info.get('language', 'N/A')}
💰 **Currency:** {info.get('currency', 'N/A')}
💵 **Cost of Living:** {info.get('cost_of_living', 'N/A')}
🌤️ **Climate:** {info.get('climate', 'N/A')}

🎓 **Popular Universities:**
{', '.join(info.get('popular_universities', []))}

🎨 **Cultural Highlights:**
{info.get('cultural_highlights', 'N/A')}

📚 **Erasmus Info:**
{info.get('erasmus_info', 'N/A')}

Would you like more specific information about studying in {info.get('name', country.title())}?
            """
            dispatcher.utter_message(text=message)
            return [SlotSet("country", country)]
        else:
            dispatcher.utter_message(
                text=f"I don't have detailed information about {country} yet, but it might still be part of the Erasmus+ program. The main participating countries include all EU member states plus Iceland, Liechtenstein, North Macedonia, Norway, Serbia, and Turkey. Would you like information about any of these countries?"
            )
            return []


class ActionFindUniversities(Action):
    def name(self) -> Text:
        return "action_find_universities"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        country = tracker.get_slot("country")
        field_of_study = tracker.get_slot("field_of_study")
        universities_db = load_json_data("universities_db.json")

        if country and field_of_study:
            country_key = country.lower()
            field_key = field_of_study.lower()

            country_data = universities_db.get(country_key, {})
            if field_key in country_data:
                unis = country_data[field_key]
                message = (
                    f"Top universities in {country.title()} for {field_of_study}:\n"
                    + "\n".join([f"• {uni}" for uni in unis])
                )
                dispatcher.utter_message(text=message)
            else:
                dispatcher.utter_message(
                    text=f"I don't have specific university recommendations for {field_of_study} in {country.title()}, but I can help you find general information about studying there."
                )
        else:
            dispatcher.utter_message(
                text="Please specify both the country and field of study you're interested in, and I'll recommend suitable universities!"
            )

        return []


class ActionBudgetCalculator(Action):
    def name(self) -> Text:
        return "action_budget_calculator"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        country = tracker.get_slot("country")
        duration = tracker.get_slot("duration")
        budget_data = load_json_data("budget_data.json")

        if country and country.lower() in budget_data:
            data = budget_data[country.lower()]
            # Simple duration parsing: assumes single number is months. Default to 5 months.
            try:
                months = int("".join(filter(str.isdigit, duration))) if duration else 5
            except (ValueError, TypeError):
                months = 5  # default

            message = f"""
💰 **Budget Estimate for {country.title()}** (per month)

📊 **Monthly Costs:**
• Budget option: €{data.get('low', 0)} 
• Comfortable: €{data.get('medium', 0)}
• Premium: €{data.get('high', 0)}

📅 **For {months} months:**
• Budget total: €{data.get('low', 0) * months}
• Comfortable total: €{data.get('medium', 0) * months}
• Premium total: €{data.get('high', 0) * months}

💡 **Includes:** Accommodation, food, transport, study materials, entertainment
💡 **Plus:** Erasmus grant will cover €150-500/month depending on country group
            """
            dispatcher.utter_message(text=message)
        else:
            dispatcher.utter_message(
                text="Please specify a country for budget calculation. I have data for Germany, Spain, France, Italy, and more."
            )

        return []


class ActionCourseFinder(Action):
    def name(self) -> Text:
        return "action_course_finder"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        field_of_study = tracker.get_slot("field_of_study")
        country = tracker.get_slot("country")
        courses_db = load_json_data("courses_db.json")

        if field_of_study and country:
            field_key = field_of_study.lower()
            country_key = country.lower()

            field_data = courses_db.get(field_key, {})
            if country_key in field_data:
                courses = field_data[country_key]
                message = f"🎓 **Recommended {field_of_study.title()} Programs in {country.title()}:**\n"
                message += "\n".join([f"• {course}" for course in courses])
                message += f"\n\nThese programs typically offer courses in English and have strong international components suitable for Erasmus students."
                dispatcher.utter_message(text=message)
            else:
                dispatcher.utter_message(
                    text=f"I don't have specific course recommendations for {field_of_study} in {country.title()}, but I can help you research universities in that country that might offer relevant programs."
                )
        else:
            dispatcher.utter_message(
                text="Please specify both your field of study and preferred country, and I'll recommend suitable courses!"
            )

        return []


class ActionPracticalChecklist(Action):
    def name(self) -> Text:
        return "action_practical_checklist"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        country = tracker.get_slot("country")
        checklists = load_json_data("practical_checklists.json")
        general_checklist = checklists.get("general", [])
        country_specific_checklists = checklists.get("country_specific", {})

        message = "📋 **Pre-Departure Checklist:**\n\n"
        message += "\n".join(general_checklist)

        if country and country.lower() in country_specific_checklists:
            message += f"\n\n🎯 **Specific for {country.title()}:**\n"
            message += "\n".join(country_specific_checklists[country.lower()])

        message += "\n\n💡 Start preparations 3-6 months before departure!"

        dispatcher.utter_message(text=message)
        return []
