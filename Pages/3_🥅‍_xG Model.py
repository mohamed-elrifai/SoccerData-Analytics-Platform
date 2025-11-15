import pickle
from pathlib import Path

import pandas as pd  # pip install pandas openpyxl
import plotly.express as px  # pip install plotly-express
import streamlit_authenticator as stauth  # pip install streamlit-authenticator
from st_aggrid import AgGrid
from st_aggrid.grid_options_builder import GridOptionsBuilder
from streamlit_option_menu import option_menu

import streamlit as st
import numpy as np
import time
from matplotlib import pyplot as plt
from  matplotlib.ticker import FuncFormatter
import seaborn as sns

from mplsoccer import (VerticalPitch, Pitch, create_transparent_cmap,
                       FontManager, arrowhead_marker, Sbopen)

st.set_page_config(page_title="SoccerData", page_icon=":chart_with_upwards_trend:", layout="wide")

# --- USER AUTHENTICATION ---
names = ["Marwan", "Coach"]
usernames = ["mmero22", "coach"]
passwords = ["marwan110", "123"]

# Save hashed passwords
hashed_passwords = stauth.Hasher(passwords).generate()

file_path = Path(__file__).parent / "hashed_pw.pkl"
with file_path.open("wb") as file:
    pickle.dump(hashed_passwords, file)

# load hashed passwords
file_path = Path(__file__).parent / "hashed_pw.pkl"
with file_path.open("rb") as file:
    hashed_passwords = pickle.load(file)

# initiate login
authenticator = stauth.Authenticate(names, usernames, hashed_passwords,
    "soccerdata", "seed", cookie_expiry_days=30)


# get login data
name, authentication_status, username = authenticator.login("Login", "main")

# check login data
if authentication_status == False:
    st.error("Username/password is incorrect")

if authentication_status == None:
    st.warning("Please enter your username and password")

# Start The Page if login is correct
if authentication_status:

    authenticator.logout("Logout", "sidebar")
    st.sidebar.title(f"Welcome {name}")
     
    ####################
    ### INTRODUCTION ###
    ####################
    
    st.title('🥅 xG Model')
    st.markdown("Welcome to SoccerData's Expected Goals Model Dashboard.")
    st.write("Here you can explore one of the most advanced and reliable statistics in football: expected goals (xG). xG measures the quality of a chance by calculating the likelihood that it will be scored from a particular position on the pitch during a particular phase of play . This metric helps you to understand the performance of players and teams beyond traditional stats like goals. \n \nYou can use our dashboard to compare players across the 2022 World Cup. You can see how each player performed in terms of xG, as well as other indicators like shots, shot accuracy, shot conversion, and more.")
    
    def get_competetion_data():
        df = pd.read_csv('Data\World Cup Qatar 2022\WC22-Matches-Data.csv')

        choices = list()
        for index, row in df.iterrows():
            choices.append(f'{index+1} - {row.home_team_name} VS {row.away_team_name} (Stage: {row.competition_stage_name}) ({row.match_date})')
            
        option = st.selectbox('Choose Match:', (choices))
        
        index = choices.index(option)
    
        return df.iloc[index]['match_id']
    

    def get_events(match_id):
        
        match_id = match_id
        events = pd.read_excel(f'Data\World Cup Qatar 2022\WC22-Event-Data\{match_id}.xlsx', sheet_name='events')
        related = pd.read_excel(f'Data\World Cup Qatar 2022\WC22-Event-Data\{match_id}.xlsx', sheet_name='related_Events')
        freeze = pd.read_excel(f'Data\World Cup Qatar 2022\WC22-Event-Data\{match_id}.xlsx', sheet_name='freeze_Frame')
        players = pd.read_excel(f'Data\World Cup Qatar 2022\WC22-Event-Data\{match_id}.xlsx', sheet_name='tactics')
        
        return events,related,freeze,players
    
    

    match_id = get_competetion_data()
    
    events, related, freeze, players = get_events(match_id)
    
    
    def get_team():
   
        choices = list()
        for index, row in events.iterrows():
            choices.append(f'{row.team_name}')
        choicess = np.array(choices)
        choices = np.unique(choicess)
        option = st.selectbox('Choose Team:', (choices))
        not_selected = [team for team in choices if team != option]
        
        return option, not_selected[0]

    def get_player():
      
        shots = events[(events.type_name == 'Shot') & (events.team_name == team)].copy()
        choices = list()
        for index, row in shots.iterrows():
            choices.append(f'{row.player_name}')
        choicess = np.array(choices)
        choices = np.unique(choicess)
        option = st.selectbox('Choose Player:', (choices))
        return option
    
    def get_other_team():
   
        choices = list()
        for index, row in events.iterrows():
            if(events.team_name != team):
                choices.append(f'{row.team_name}')
        choices = np.unique(choices)
        
        return choices
    
    team, other_team = get_team()
    player = get_player()

    fm_rubik = FontManager('https://raw.githubusercontent.com/google/fonts/main/ofl/'
                       'rubikmonoone/RubikMonoOne-Regular.ttf')
    
    events = pd.read_excel(f'Data\World Cup Qatar 2022\WC22-Event-Data\{match_id}.xlsx', sheet_name='events')
    shots = events[(events.type_name == 'Shot') & (events.team_name == team) & (events.player_name == player)].copy()
    shots_num =int(len(shots))
    goals= shots[shots.outcome_name == 'Goal'].copy()
    goals_num = int(len(goals))
    non_goals = shots[shots.outcome_name != 'Goal'].copy()
    xg_sum = float(shots['shot_statsbomb_xg'].sum())
    xg_sum_format = '{:.2f}'.format(xg_sum)
    xg_dif = float(goals_num) - float(xg_sum)
    xg_dif_format = '{:+.2f}'.format(xg_dif)
    xg_shot = 0 if shots_num == 0 else xg_sum / shots_num
    xg_shot_format = '{:.2f}'.format(xg_shot)
    shots_goal = 0 if goals_num == 0 else shots_num / goals_num
    shots_goal_format = '{:.2f}'.format(shots_goal)
    
    pitch = VerticalPitch(pad_bottom=0.5,  # pitch extends slightly below halfway line
                      half=True,  # half of a pitch
                      pitch_color='#000000', line_color='white',
                      goal_type='box',
                      goal_alpha=0.8, # control the goal transparency
                      corner_arcs=True) 
    
    fig, ax = pitch.draw(figsize=(12, 10))
    
    #pitch.annotate(text='center', xytext=(50, 50), xy=(55, 40), ha='center', va='center',ax=ax)
    
    # plot non-goal shots with hatch
    sc1 = pitch.scatter(non_goals.x, non_goals.y,
                        # size varies between 100 and 1900 (points squared)
                        s=(non_goals.shot_statsbomb_xg * 1900) + 100,
                        edgecolors='red',  # give the markers a charcoal border
                        c='white',  # no facecolor for the markers
                        hatch= '//////',  # the all important hatch (triple diagonal lines)
                        marker='o',
                        ax=ax)
    
    # plot goal shots with a football marker
    # 'edgecolors' sets the color of the pentagons and edges, 'c' sets the color of the hexagons
    sc2 = pitch.scatter(goals.x, goals.y,
                        # size varies between 100 and 1900 (points squared)
                        s=(goals.shot_statsbomb_xg * 1900) + 100,
                        edgecolors='#003e6b',
                        linewidth=0.6,
                        c='white',
                        marker='football',
                        ax=ax)
    
    txt = ax.text(x=40, y=80, s=f'{player}\nshots\nversus {other_team}',
                  size=15,
                  # here i am using a downloaded font from google fonts instead of passing a fontdict
                  fontproperties=fm_rubik.prop, color=pitch.line_color,
                  va='center', ha='center')
    txt2 = ax.text(x=60, y=66, s=f'Shots = {shots_num}\nGoals = {goals_num} \nxG sum = {xg_sum_format}\nxG dif = {xg_dif_format}\nxG per shot = {xg_shot_format}\nshots per goal = {shots_goal_format}',
                  size=10,
                  # here i am using a downloaded font from google fonts instead of passing a fontdict
                  fontproperties=fm_rubik.prop, color=pitch.line_color,
                  va='top', ha='left')
    
    end = ax.text(1, 62, '@SoccerData', color=pitch.line_color,
                    va='top', ha='left', fontsize=10,
                    fontproperties=fm_rubik.prop)
    st.write("#")
    col10, col11, col12 = st.columns(3)
    col11.pyplot(fig)
    
    gb = GridOptionsBuilder.from_dataframe(shots)
    gb.configure_side_bar()
    gb.configure_pagination(enabled = True)
    gridOptions = gb.build()

    AgGrid(shots, gridOptions=gridOptions,fit_columns_on_grid_load = False )