from drafter import *
from bakery import assert_equal
from dataclasses import dataclass
import random

activity = ["Li","K","Ba","Ca","Na","Mg","Al","Mn","Zn","Cr","Fe","Cd","Co","Ni","Sn","Pb","H2","Cu","Ag","Hg","Pt","Au"]

set_website_style("sakura")

add_website_css("""
.notice {
    border: 2px solid lawngreen;
    padding: 12px;
    margin: 8px 0;
}
""")

add_website_css("""
button {
    background-color: palegreen;
    color: forestgreen;
    border: 2px solid forestgreen;
    padding: 8px 16px;
}
""")

def get_reactant_number(reactant: str) -> int:
    if reactant not in activity:
        return -1
    else: 
        for index, element in enumerate(activity):
            if reactant == element:
                return index
        
        
assert_equal(get_reactant_number("Na"),4)
assert_equal(get_reactant_number("Al"),6)
assert_equal(get_reactant_number("Zn"),8)

def reaction_works(reactant1: str, reactant2: str) -> int:
    reactant1_number = get_reactant_number(reactant1)
    reactant2_number = get_reactant_number(reactant2) #the one with ions
    if reactant1_number == -1 or reactant2_number == -1:
        return -1
    if reactant1_number < reactant2_number:
        return 1
    else:
        return 0                
    
assert_equal(reaction_works("Li","Al"), 1)
assert_equal(reaction_works("Al","Li"), 0)
assert_equal(reaction_works("Ni","Na"), 0)
assert_equal(reaction_works("Sn","Sn"), 0)
assert_equal(reaction_works("Je","Sn"), -1)
                
@dataclass
class Question:
    reactant1 : str
    reactant2: str
    expected_products : str
    will_work : bool
    explanation : str

@dataclass
class State:
    reactant1 : str
    reactant2 : str
    status : str
    anion : str
    products : str
    score : int
    questions : list[Question]
    position : int
    
QUESTIONS = [
    Question("Fe(s)","CuSO4(aq)","FeSO4(aq) + Cu(s)",True, "Iron is higher on the activity series than Copper."),
    Question("Cu(s)","HCl(aq)","No reaction",False, "Copper is lower on the activity series than hydrogen!"),
    Question("2Na(s)","2H2O(l)","2NaOH(aq) + H2(g)",True, "Sodium is higher on the activity series than hydrogen!"),
    Question("Ag(s)","ZnSO4(aq)","No reaction",False, "Silver is lower on the activity series than Zinc!"),
    Question("2Al(s)","Fe2O3(s)","Al2O3(s) + 2Fe(l)",True, "Aluminium is higher on the activity series than Iron!"),
    Question("Cl2(g)","2KBr(aq)","2KCl(aq) + Br2(l)",True, "Chlorine sits higher in Group 17 than Bromine!"),
    Question("Au(s)","HNO3(aq)","No Reaction",False, "Gold is below hydrogen on the activity series!"),
    Question("Fe(s)","ZnSO4(aq)","No Reaction",False, "Iron is lower on the activity series than Zinc!")
    ]

@route
def index(state:State) -> Page:
    return Page(state, [
        Header("Single Displacement Redox Reaction Simulator!"),
        "Choose guided simulation or practice mode (for the experts)!",
        "\n",
        Button("Guided Practice","simulation"),
        Button("Practice Mode","practice_page")
        ])

@route
def simulation(state:State) -> Page:
    return Page(state, [
        Header("Guided Practice!"),
        "Instructions: Input two reactants in the boxes below. The first box should be in its' solid state, while the second box (after the +) is in its' liquid/aqueous state.",
        "The third box (after the second) should contain its' attachment (Ex. OH, SO4, etc). Do NOT input charges (Ex. -2, +1), and make sure everything spelled correctly!",
        "\n",
        bold("Do not add coefficients/balance the reactants! The simulation will not work."),
        TextBox("first_reactant",state.reactant1),
        "+",
        TextBox("second_reactant",state.reactant2),
        TextBox("attachment",state.anion),
        Button("React!","react"),
        "\n",
        state.status,
        "\n",
        "Expected products:",
        state.products,
        "\n",
        Button("Go Back","index"),
        Button("Check Activity Series","sim_activity_list")
        ])

@route
def react(state:State,first_reactant: str, second_reactant: str, attachment: str) -> Page:
    state.reactant1 = first_reactant
    state.reactant2 = second_reactant
    state.anion = attachment
    works = reaction_works(state.reactant1, state.reactant2)
    if works == -1:
        state.status = "ERROR. Reactant(s) not in activity series. Please be sure reactants are spelled correctly."
    elif works == 1:
        state.status = "Reaction will happen!"
        state.products = state.reactant1 + state.anion + " + " + state.reactant2
    elif works == 0:
        state.status = "Reaction will not happen!"
        state.products = state.reactant1 + " + " + state.reactant2 + state.anion
    return simulation(state)

@route
def practice_page(state:State) -> Page:
    question = state.questions[state.position]
    return Page(state, [
        Header("Practice mode!"),
        "Instructions: Two reactants will appear below. See if they react or not!",
        "\n",
        "Score:",
        state.score, 
        "\n",
        question.reactant1, " + ", question.reactant2,
        Button("Skip!","skip"),
        "\n",
        Button("Will react","practice_explanation", Argument("chosen",True)),
        Button("Will not react","practice_explanation",Argument("chosen",False)),
        Button("Check Series","activity_list"),
        Button("Go Back","index")
        ])

@route
def skip(state:State) -> Page:
    state.position = random.randint(0,7)
    return practice_page(state)
    

@route
def activity_list(state:State) -> Page:
    position = state.position
    return Page(state, [
        "The following oxidation list is as followed:",
        Div("Li, K, Ba, Ca, Na, Mg, Al, Mn, Zn, Cr, Fe, Cd, Co, Ni, Sn, Pb, H2, Cu, Ag, Hg, Pt, Au", classes="notice"),
        "\n",
        Button("Go Back","practice_page"),
        ])

@route
def sim_activity_list(state:State) -> Page:
    return Page(state, [
        "The following oxidation list is as followed:",
        Div("Li, K, Ba, Ca, Na, Mg, Al, Mn, Zn, Cr, Fe, Cd, Co, Ni, Sn, Pb, H2, Cu, Ag, Hg, Pt, Au", classes="notice"),
        "\n",
        "The periodic table and common polytomic ions are also included! Try experimenting!",
        Button("Go Back","simulation"),
        Image("periodic_table.webp"),
        Image("polytomic_ions.png")
        ])

@route
def practice_explanation(state:State, chosen: bool) -> Page:
    question = state.questions[state.position] 
    state.position = random.randint(0,7)
    explanation = question.explanation
    if chosen == question.will_work:
        state.score = state.score + 1
        message = "That's correct!"
        incorrect = ""
    else:
        message = "Incorrect!"
        incorrect = "Check the activity series again!"
    return Page(state, [
        Header(message),
        "The expected products are", question.expected_products,
        "\n",
        explanation,
        "\n",
        incorrect, "\n",
        Button("Try Again","practice_page"),
        Button("Return to Menu","index")
        ])

start_server(State("", "", "","","",0, QUESTIONS, 0))

# assert_equal tests below

#index
test_state = State("", "", "", "", "", 0, QUESTIONS, 0)
result = index(test_state)
assert_equal(result.state, test_state)

#practice_explanation
result = practice_explanation(test_state, True)
assert_equal(result.state.score, 1)

#simulation
result = simulation(test_state)
assert_equal(result.state, test_state)
assert_equal(result.content[0], Header("Guided Practice!"))

#react
result = react(test_state, "Na", "Cu", "SO4")

assert_equal(result.state.reactant1, "Na")
assert_equal(result.state.reactant2, "Cu")
assert_equal(result.state.anion, "SO4")
assert_equal(result.state.status, "Reaction will happen! Explanation here!")
assert_equal(result.state.products, "NaSO4 + Cu")
