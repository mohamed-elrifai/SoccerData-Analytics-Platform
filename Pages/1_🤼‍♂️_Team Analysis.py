import pickle
from pathlib import Path

import streamlit as st
import numpy as np
import pandas as pd

import plotly.express as px  # pip install plotly-express
import streamlit_authenticator as stauth  # pip install streamlit-authenticator
from streamlit_option_menu import option_menu

import time
from  matplotlib.ticker import FuncFormatter
import seaborn as sns

import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from mplsoccer import Pitch, FontManager, Sbopen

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
     
    st.title('⚽ SoccerData')
    st.markdown("Welcome to SoccerData, your ultimate source of all the data and insights.")
    st.markdown("The 22nd edition of the FIFA World Cup was held in Qatar from 20 November to 18 December 2022. It was the first World Cup hosted in the Arab world and the Muslim world.")
             
    selection = option_menu(None, ["Home Team", "Away Team"],
                            icons=['house-door-fill', 'arrow-up-right-circle-fill'], default_index=0, orientation="horizontal")
    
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
    
    home_team, away_team = events.team_name.sort_values().unique()
    
    if selection == 'Home Team':
        
        def get_formations(df, team):
            formations = df.groupby('team_name').tactics_formation.unique()[team]
            formations = formations[~np.isnan(formations)]
            
            formations = formations.astype('int')
            # formations = formations.astype('str')
            
            # for i, text in enumerate(formations):
            #     # Insert '-' after every character
            #     formations[i] = '-'.join(text[i:i + 1] for i in range(0, len(text)))

            return formations


        def Plot_Passing_Network(events, players, TEAM, OPPONENT, FORMATION):
            
            # Adding on the last tactics id and formation for the team for each event
            events.loc[events.tactics_formation.notnull(), 'tactics_id'] = events.loc[
            events.tactics_formation.notnull(), 'id']
            events[['tactics_id', 'tactics_formation']] = events.groupby('team_name')[[
            'tactics_id', 'tactics_formation']].ffill()
            
            
            # Add the abbreviated player position to the players dataframe
            formation_dict = {1: 'GK', 2: 'RB', 3: 'RCB', 4: 'CB', 5: 'LCB', 6: 'LB', 7: 'RWB',
                          8: 'LWB', 9: 'RDM', 10: 'CDM', 11: 'LDM', 12: 'RM', 13: 'RCM',
                          14: 'CM', 15: 'LCM', 16: 'LM', 17: 'RW', 18: 'RAM', 19: 'CAM',
                          20: 'LAM', 21: 'LW', 22: 'RCF', 23: 'ST', 24: 'LCF', 25: 'SS'}
            players['position_abbreviation'] = players.position_id.map(formation_dict)
            
            
            # Add on the subsitutions to the players dataframe, where players are subbed on but the formation doesn't change
            sub = events.loc[events.type_name == 'Substitution', ['tactics_id', 'player_id', 'substitution_replacement_id', 'substitution_replacement_name']]
            players_sub = players.merge(sub.rename({'tactics_id': 'id'}, axis='columns'),
                                        on=['id', 'player_id'], how='inner', validate='1:1')
            players_sub = (players_sub[['id', 'substitution_replacement_id', 'position_abbreviation']].rename({'substitution_replacement_id': 'player_id'}, axis='columns'))
            players = pd.concat([players, players_sub])
            players.rename({'id': 'tactics_id'}, axis='columns', inplace=True)
            players = players[['tactics_id', 'player_id', 'position_abbreviation']]
            
            # add on the position the player was playing in the formation to the events dataframe
            events = events.merge(players, on=['tactics_id', 'player_id'], how='left', validate='m:1')
            # add on the position the receipient was playing in the formation to the events dataframe
            events = events.merge(players.rename({'player_id': 'pass_recipient_id'}, axis='columns'),
                                on=['tactics_id', 'pass_recipient_id'], how='left', validate='m:1', suffixes=['', '_receipt'])
            
            # Filter passes by chosen formation, then group all passes and receipts to calculate avg x, avg y, count of events for each slot in the formation
            pass_cols = ['id', 'position_abbreviation', 'position_abbreviation_receipt']
            passes_formation = events.loc[(events.team_name == TEAM) & (events.type_name == 'Pass') &
                                      (events.tactics_formation == FORMATION) &
                                      (events.position_abbreviation_receipt.notnull()), pass_cols].copy()
            location_cols = ['position_abbreviation', 'x', 'y']
            location_formation = events.loc[(events.team_name == TEAM) &
                                        (events.type_name.isin(['Pass', 'Ball Receipt'])) &
                                        (events.tactics_formation == FORMATION), location_cols].copy()

            # average locations
            average_locs_and_count = (location_formation.groupby('position_abbreviation').agg({'x': ['mean'], 'y': ['mean', 'count']}))
            average_locs_and_count.columns = ['x', 'y', 'count']

            # calculate the number of passes between each position (using min/ max so we get passes both ways)
            passes_formation['pos_max'] = (passes_formation[['position_abbreviation', 'position_abbreviation_receipt']].max(axis='columns'))
            passes_formation['pos_min'] = (passes_formation[['position_abbreviation', 'position_abbreviation_receipt']].min(axis='columns'))
            passes_between = passes_formation.groupby(['pos_min', 'pos_max']).id.count().reset_index()
            passes_between.rename({'id': 'pass_count'}, axis='columns', inplace=True)

            # add on the location of each player so we have the start and end positions of the lines
            passes_between = passes_between.merge(average_locs_and_count, left_on='pos_min', right_index=True)
            passes_between = passes_between.merge(average_locs_and_count, left_on='pos_max', right_index=True, suffixes=['', '_end'])
            
            
            # Calculate the line width and marker sizes relative to the largest counts
            MAX_LINE_WIDTH = 18
            MAX_MARKER_SIZE = 3000
            passes_between['width'] = (passes_between.pass_count / passes_between.pass_count.max() * MAX_LINE_WIDTH)
            average_locs_and_count['marker_size'] = (average_locs_and_count['count'] / average_locs_and_count['count'].max() * MAX_MARKER_SIZE)
            
            # Set color to make the lines more transparent when fewer passes are made
            MIN_TRANSPARENCY = 0.3
            color = np.array(to_rgba('white'))
            color = np.tile(color, (len(passes_between), 1))
            c_transparency = passes_between.pass_count / passes_between.pass_count.max()
            c_transparency = (c_transparency * (1 - MIN_TRANSPARENCY)) + MIN_TRANSPARENCY
            color[:, 3] = c_transparency
            
            # Plotting
            pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc')
            fig, axs = pitch.grid(figheight=10, title_height=0.08, endnote_space=0,
                                  axis=False,
                                  title_space=0, grid_height=0.82, endnote_height=0.05)
            fig.set_facecolor("#22312b")
            pass_lines = pitch.lines(passes_between.x, passes_between.y,
                                     passes_between.x_end, passes_between.y_end, lw=passes_between.width,
                                     color=color, zorder=1, ax=axs['pitch'])
            pass_nodes = pitch.scatter(average_locs_and_count.x, average_locs_and_count.y,
                                       s=average_locs_and_count.marker_size,
                                       color='red', edgecolors='black', linewidth=1, alpha=1, ax=axs['pitch'])
            for index, row in average_locs_and_count.iterrows():
                pitch.annotate(row.name, xy=(row.x, row.y), c='white', va='center',
                               ha='center', size=16, weight='bold', ax=axs['pitch'])
            
            # Load a custom font.
            URL = 'https://raw.githubusercontent.com/google/fonts/main/apache/roboto/Roboto%5Bwdth,wght%5D.ttf'
            robotto_regular = FontManager(URL)
            
            # endnote /title
            axs['endnote'].text(1, 0.5, 'Data Source: StatsBomb', color='#c7d5cc',
                                va='center', ha='right', fontsize=15,
                                fontproperties=robotto_regular.prop)
            TITLE_TEXT = f'{TEAM}, {FORMATION} formation'
            SUBTITLE_TEXT = f'Versus {OPPONENT},  2022 World Cup'
            axs['title'].text(0.5, 0.7, TITLE_TEXT, color='#c7d5cc',
                              va='center', ha='center', fontproperties=robotto_regular.prop, fontsize=30)
            axs['title'].text(0.5, 0.25, SUBTITLE_TEXT, color='#c7d5cc',
                              va='center', ha='center', fontproperties=robotto_regular.prop, fontsize=18)
            
            st.pyplot(fig)



        row4_spacer1, row4_1, row4_spacer2 = st.columns((.2, 7.1, .2))
        
        with row4_1:
             st.subheader('Passing Network')
             
        row5_spacer1, row5_1, row5_spacer2, row5_2, row5_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row5_1:
             st.markdown('A passing network is a data visualization tool that shows the passing patterns of a team in a football match. It can help to analyze the style, strategy, and effectiveness of the passing game. A passing network consists of nodes and lines. The nodes represent the players, and the lines represent the passes between them. The size of the nodes and the thickness of the lines indicate the number of passes completed by each pair of players. A passing network also show the average positions of the players on the pitch, and the areas where they make the most passes.')    
             formation_selected = st.selectbox ("Choose a Formation: ", list(get_formations(events, home_team)))
             
        with row5_2:
            Plot_Passing_Network(events, players, home_team, away_team, formation_selected)     
             
        def Plot_Passes(events, TEAM, OPPONENT):
            import matplotlib.pyplot as plt
            from matplotlib import rcParams
            
            from mplsoccer import Pitch, VerticalPitch, FontManager, Sbopen
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            df = events
            team1 = TEAM
            team2 = OPPONENT
            mask_team1 = (df.type_name == 'Pass') & (df.team_name == team1)
            passes = df.loc[mask_team1, ['x', 'y', 'end_x', 'end_y', 'outcome_name']]
            mask_complete = passes.outcome_name.isnull()
            
            pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc')
            fig, axs = pitch.grid(endnote_height=0.03, endnote_space=0, figheight=12,
                      title_height=0.06, title_space=0,
                      # Turn off the endnote/title axis. I usually do this after
                      # I am happy with the chart layout and text placement
                      axis=False,
                      grid_height=0.86)
            fig.set_facecolor('#22312b')
            
            # Plot the completed passes
            lc1 = pitch.lines(passes[mask_complete].x, passes[mask_complete].y,
                              passes[mask_complete].end_x, passes[mask_complete].end_y,
                              lw=5, transparent=True, comet=True, label='completed passes',
                              color='#ad993c', ax=axs['pitch'])
            
            # Plot the other passes
            lc2 = pitch.lines(passes[~mask_complete].x, passes[~mask_complete].y,
                              passes[~mask_complete].end_x, passes[~mask_complete].end_y,
                              lw=5, transparent=True, comet=True, label='other passes',
                              color='#ba4f45', ax=axs['pitch'])
            
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            # setup the legend
            legend = axs['pitch'].legend(facecolor='#22312b', handlelength=5, edgecolor='None',
                                         prop=robotto_regular.prop, loc='upper left')
            for text in legend.get_texts():
                text.set_fontsize(25)
            
            # endnote and title
            axs['endnote'].text(1, 0.5, '@SoccerData', va='center', ha='right', fontsize=20,
                                fontproperties=robotto_regular.prop, color='#dee6ea')
            ax_title = axs['title'].text(0.5, 0.5, f'{team1} passes vs {team2}', color='#dee6ea',
                                         va='center', ha='center',
                                         fontproperties=robotto_regular.prop, fontsize=25)
                            
            st.pyplot(fig)
            
        row6_spacer1, row6_1, row6_spacer2 = st.columns((.2, 7.1, .2))
        
        with row6_1:
             st.subheader('Passing Plot')
             
        row7_spacer1, row7_1, row7_spacer2, row7_2, row7_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row7_1:
             st.markdown('A passing plot is a data visualization tool that shows the locations and trajectories of passes on the pitch in a football match. Plotting passes in football is a way of analyzing and visualizing the passing patterns of a team. It involves using data and graphics to show the frequency, direction, distance, and outcome of passes made during a match. Plotting passes can help identify the strengths and weaknesses of a team’s passing network, and reveal the strategies and tactics used by different teams or players. It can help to analyze the spatial aspects of the passing game, such as the distribution, direction, and quality of passes. A passing plot consists of lines. The lines represent the passes. The color of the lines indicates the outcome of the pass.')    

        with row7_2:
            Plot_Passes(events, home_team, away_team)
            
            
            
        def Plot_Passes_Shot(events, TEAM, OPPONENT):
            import matplotlib.pyplot as plt
            from matplotlib import rcParams
            
            from mplsoccer import Pitch, VerticalPitch, FontManager, Sbopen
            
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            df = events
            team1 = TEAM
            team2 = OPPONENT
            df_pass = df.loc[(df.pass_assisted_shot_id.notnull()) & (df.team_name == team1),
                             ['x', 'y', 'end_x', 'end_y', 'pass_assisted_shot_id']]
            
            df_shot = (df.loc[(df.type_name == 'Shot') & (df.team_name == team1),
                              ['id', 'outcome_name', 'shot_statsbomb_xg']]
                       .rename({'id': 'pass_assisted_shot_id'}, axis=1))
            
            df_pass = df_pass.merge(df_shot, how='left').drop('pass_assisted_shot_id', axis=1)
            
            mask_goal = df_pass.outcome_name == 'Goal'
            
            # Setup the pitch
            pitch = VerticalPitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc',
                                  half=True, pad_top=2)
            fig, axs = pitch.grid(endnote_height=0.03, endnote_space=0, figheight=12,
                                  title_height=0.08, title_space=0, axis=False,
                                  grid_height=0.82)
            fig.set_facecolor('#22312b')
            
            # Plot the completed passes
            pitch.lines(df_pass.x, df_pass.y, df_pass.end_x, df_pass.end_y,
                        lw=10, transparent=True, comet=True, cmap='jet',
                        label='pass leading to shot', ax=axs['pitch'])
            
            # Plot the goals
            pitch.scatter(df_pass[mask_goal].end_x, df_pass[mask_goal].end_y, s=700,
                          marker='football', edgecolors='black', c='white', zorder=2,
                          label='goal', ax=axs['pitch'])
            pitch.scatter(df_pass[~mask_goal].end_x, df_pass[~mask_goal].end_y,
                          edgecolors='white', c='#22312b', s=700, zorder=2,
                          label='shot', ax=axs['pitch'])
            
            # endnote and title
            axs['endnote'].text(1, 0.5, '@SoccerData', va='center', ha='right', fontsize=25,
                                fontproperties=robotto_regular.prop, color='#dee6ea')
            axs['title'].text(0.5, 0.5, f'{team1} passes leading to shots \n vs {team2}', color='#dee6ea',
                              va='center', ha='center',
                              fontproperties=robotto_regular.prop, fontsize=25)
            
            # set legend
            legend = axs['pitch'].legend(facecolor='#22312b', edgecolor='None',
                                         loc='lower center', handlelength=4)
            for text in legend.get_texts():
                text.set_fontproperties(robotto_regular.prop)
                text.set_fontsize(25)
            st.pyplot(fig)
        
        row8_spacer1, row8_1, row8_spacer2 = st.columns((.2, 7.1, .2))
        
        with row8_1:
             st.subheader('Passes Leading to Shots')
             
        row9_spacer1, row9_1, row9_spacer2, row9_2, row9_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row9_1:
             st.markdown(' A pass leading to a shot is a data analysis tool that shows the final pass that results in the recipient of the ball having an attempt at goal. It can help to analyze the quality and creativity of the passing game, such as the number and direction of passes leading to shots, and the location of shots. A pass leading to a shot consists of a point and a line. The point represents the location of the shot or goal, and the line represents the direction and distance of the pass.')    

        with row9_2:
            Plot_Passes_Shot(events, home_team, away_team)
            
        def Plot_Pass_Flow(events, TEAM, OPPONENT):
            from matplotlib import rcParams
            import matplotlib.pyplot as plt
            from matplotlib.colors import LinearSegmentedColormap
            
            from mplsoccer import Pitch, FontManager, Sbopen
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            df = events
            team1 = TEAM
            team2 = OPPONENT        
            mask_team1 = (df.type_name == 'Pass') & (df.team_name == team1)
            df_pass = df.loc[mask_team1, ['x', 'y', 'end_x', 'end_y', 'outcome_name']]
            mask_complete = df_pass.outcome_name.isnull()
            pitch = Pitch(pitch_type='statsbomb',  line_zorder=2, line_color='#c7d5cc', pitch_color='#22312b')
            bins = (6, 4)
            fig, ax = pitch.draw(figsize=(16, 11), constrained_layout=True, tight_layout=False)
            fig.set_facecolor('#22312b')
            
            # plot the heatmap - darker colors = more passes originating from that square
            bs_heatmap = pitch.bin_statistic(df_pass.x, df_pass.y, statistic='count', bins=bins)
            hm = pitch.heatmap(bs_heatmap, ax=ax, cmap='Reds')
            
            # plot the pass flow map with a custom color map and the arrows scaled by the average pass length
            # the longer the arrow the greater the average pass length in the cell
            grey = LinearSegmentedColormap.from_list('custom cmap', ['#DADADA', 'black'])
            fm = pitch.flow(df_pass.x, df_pass.y, df_pass.end_x, df_pass.end_y, cmap=grey,
                            arrow_type='scale', arrow_length=15, bins=bins, ax=ax)
            
            ax_title = ax.set_title(f'{team1} pass flow map vs {team2}', fontsize=30, pad=-20)
            st.pyplot(fig)
        
        row10_spacer1, row10_1, row10_spacer2 = st.columns((.2, 7.1, .2))
        
        with row10_1:
             st.subheader('Passing Flow')
             
        row11_spacer1, row11_1, row11_spacer2, row11_2, row11_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row11_1:
             st.markdown("Passing flow in football is a way of describing and illustrating the movement and direction of passes within a team or a match. It can help to analyze the distribution and movement of passes across the field, such as the balance, width, depth, and tempo of passes. It involves using data and arrows to show the sequence and order of passes made by players, and how they change the position and orientation of the ball. Passing flow can help reveal the dynamics and patterns of a team's passing network, and how they create or exploit opportunities. A pass flow consists of arrows and boxes. The arrow direction represents the average pass direction, and the arrow length represents the average pass length, and the boxes represent the frequency of passes in that area.")    

        with row11_2:
            Plot_Pass_Flow(events, home_team, away_team)
            
    elif selection == 'Away Team':
        
        def get_formations(df, team):
            formations = df.groupby('team_name').tactics_formation.unique()[team]
            formations = formations[~np.isnan(formations)]
            
            formations = formations.astype('int')
            # formations = formations.astype('str')
            
            # for i, text in enumerate(formations):
            #     # Insert '-' after every character
            #     formations[i] = '-'.join(text[i:i + 1] for i in range(0, len(text)))

            return formations


        def Plot_Passing_Network(events, players, TEAM, OPPONENT, FORMATION):
            
            # Adding on the last tactics id and formation for the team for each event
            events.loc[events.tactics_formation.notnull(), 'tactics_id'] = events.loc[
            events.tactics_formation.notnull(), 'id']
            events[['tactics_id', 'tactics_formation']] = events.groupby('team_name')[[
            'tactics_id', 'tactics_formation']].ffill()
            
            
            # Add the abbreviated player position to the players dataframe
            formation_dict = {1: 'GK', 2: 'RB', 3: 'RCB', 4: 'CB', 5: 'LCB', 6: 'LB', 7: 'RWB',
                          8: 'LWB', 9: 'RDM', 10: 'CDM', 11: 'LDM', 12: 'RM', 13: 'RCM',
                          14: 'CM', 15: 'LCM', 16: 'LM', 17: 'RW', 18: 'RAM', 19: 'CAM',
                          20: 'LAM', 21: 'LW', 22: 'RCF', 23: 'ST', 24: 'LCF', 25: 'SS'}
            players['position_abbreviation'] = players.position_id.map(formation_dict)
            
            
            # Add on the subsitutions to the players dataframe, where players are subbed on but the formation doesn't change
            sub = events.loc[events.type_name == 'Substitution', ['tactics_id', 'player_id', 'substitution_replacement_id', 'substitution_replacement_name']]
            players_sub = players.merge(sub.rename({'tactics_id': 'id'}, axis='columns'),
                                        on=['id', 'player_id'], how='inner', validate='1:1')
            players_sub = (players_sub[['id', 'substitution_replacement_id', 'position_abbreviation']].rename({'substitution_replacement_id': 'player_id'}, axis='columns'))
            players = pd.concat([players, players_sub])
            players.rename({'id': 'tactics_id'}, axis='columns', inplace=True)
            players = players[['tactics_id', 'player_id', 'position_abbreviation']]
            
            # add on the position the player was playing in the formation to the events dataframe
            events = events.merge(players, on=['tactics_id', 'player_id'], how='left', validate='m:1')
            # add on the position the receipient was playing in the formation to the events dataframe
            events = events.merge(players.rename({'player_id': 'pass_recipient_id'}, axis='columns'),
                                on=['tactics_id', 'pass_recipient_id'], how='left', validate='m:1', suffixes=['', '_receipt'])
            
            # Filter passes by chosen formation, then group all passes and receipts to calculate avg x, avg y, count of events for each slot in the formation
            pass_cols = ['id', 'position_abbreviation', 'position_abbreviation_receipt']
            passes_formation = events.loc[(events.team_name == TEAM) & (events.type_name == 'Pass') &
                                      (events.tactics_formation == FORMATION) &
                                      (events.position_abbreviation_receipt.notnull()), pass_cols].copy()
            location_cols = ['position_abbreviation', 'x', 'y']
            location_formation = events.loc[(events.team_name == TEAM) &
                                        (events.type_name.isin(['Pass', 'Ball Receipt'])) &
                                        (events.tactics_formation == FORMATION), location_cols].copy()

            # average locations
            average_locs_and_count = (location_formation.groupby('position_abbreviation').agg({'x': ['mean'], 'y': ['mean', 'count']}))
            average_locs_and_count.columns = ['x', 'y', 'count']

            # calculate the number of passes between each position (using min/ max so we get passes both ways)
            passes_formation['pos_max'] = (passes_formation[['position_abbreviation', 'position_abbreviation_receipt']].max(axis='columns'))
            passes_formation['pos_min'] = (passes_formation[['position_abbreviation', 'position_abbreviation_receipt']].min(axis='columns'))
            passes_between = passes_formation.groupby(['pos_min', 'pos_max']).id.count().reset_index()
            passes_between.rename({'id': 'pass_count'}, axis='columns', inplace=True)

            # add on the location of each player so we have the start and end positions of the lines
            passes_between = passes_between.merge(average_locs_and_count, left_on='pos_min', right_index=True)
            passes_between = passes_between.merge(average_locs_and_count, left_on='pos_max', right_index=True, suffixes=['', '_end'])
            
            
            # Calculate the line width and marker sizes relative to the largest counts
            MAX_LINE_WIDTH = 18
            MAX_MARKER_SIZE = 3000
            passes_between['width'] = (passes_between.pass_count / passes_between.pass_count.max() * MAX_LINE_WIDTH)
            average_locs_and_count['marker_size'] = (average_locs_and_count['count'] / average_locs_and_count['count'].max() * MAX_MARKER_SIZE)
            
            # Set color to make the lines more transparent when fewer passes are made
            MIN_TRANSPARENCY = 0.3
            color = np.array(to_rgba('white'))
            color = np.tile(color, (len(passes_between), 1))
            c_transparency = passes_between.pass_count / passes_between.pass_count.max()
            c_transparency = (c_transparency * (1 - MIN_TRANSPARENCY)) + MIN_TRANSPARENCY
            color[:, 3] = c_transparency
            
            
            
            
            # Plotting
            pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc')
                
                
            fig, axs = pitch.grid(figheight=10, title_height=0.08, endnote_space=0,
                                  # Turn off the endnote/title axis. I usually do this after
                                  # I am happy with the chart layout and text placement
                                  axis=False,
                                  title_space=0, grid_height=0.82, endnote_height=0.05)
            fig.set_facecolor("#22312b")
            pass_lines = pitch.lines(passes_between.x, passes_between.y,
                                     passes_between.x_end, passes_between.y_end, lw=passes_between.width,
                                     color=color, zorder=1, ax=axs['pitch'])
            pass_nodes = pitch.scatter(average_locs_and_count.x, average_locs_and_count.y,
                                       s=average_locs_and_count.marker_size,
                                       color='red', edgecolors='black', linewidth=1, alpha=1, ax=axs['pitch'])
            for index, row in average_locs_and_count.iterrows():
                pitch.annotate(row.name, xy=(row.x, row.y), c='white', va='center',
                               ha='center', size=16, weight='bold', ax=axs['pitch'])
            
            # Load a custom font.
            URL = 'https://raw.githubusercontent.com/google/fonts/main/apache/roboto/Roboto%5Bwdth,wght%5D.ttf'
            robotto_regular = FontManager(URL)
            
            # endnote /title
            axs['endnote'].text(1, 0.5, 'Data Source: StatsBomb', color='#c7d5cc',
                                va='center', ha='right', fontsize=15,
                                fontproperties=robotto_regular.prop)
            TITLE_TEXT = f'{TEAM}, {FORMATION} formation'
            SUBTITLE_TEXT = f'Versus {OPPONENT},  2022 World Cup'
            axs['title'].text(0.5, 0.7, TITLE_TEXT, color='#c7d5cc',
                              va='center', ha='center', fontproperties=robotto_regular.prop, fontsize=30)
            axs['title'].text(0.5, 0.25, SUBTITLE_TEXT, color='#c7d5cc',
                              va='center', ha='center', fontproperties=robotto_regular.prop, fontsize=18)

            st.pyplot(fig)



        row4_spacer1, row4_1, row4_spacer2 = st.columns((.2, 7.1, .2))
        
        with row4_1:
             st.subheader('Passing Network')
             
        row5_spacer1, row5_1, row5_spacer2, row5_2, row5_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row5_1:
             st.markdown('A passing network is a data visualization tool that shows the passing patterns of a team in a football match. It can help to analyze the style, strategy, and effectiveness of the passing game. A passing network consists of nodes and lines. The nodes represent the players, and the lines represent the passes between them. The size of the nodes and the thickness of the lines indicate the number of passes completed by each pair of players. A passing network also show the average positions of the players on the pitch, and the areas where they make the most passes')    
             formation_selected = st.selectbox ("Choose a Formation: ", list(get_formations(events, away_team)))
             
        with row5_2:
                Plot_Passing_Network(events, players, away_team, home_team, formation_selected)     

        def Plot_Passes(events, TEAM, OPPONENT):
            import matplotlib.pyplot as plt
            from matplotlib import rcParams
            
            from mplsoccer import Pitch, VerticalPitch, FontManager, Sbopen
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            df = events
            team1 = TEAM
            team2 = OPPONENT
            mask_team1 = (df.type_name == 'Pass') & (df.team_name == team1)
            passes = df.loc[mask_team1, ['x', 'y', 'end_x', 'end_y', 'outcome_name']]
            mask_complete = passes.outcome_name.isnull()
            
            pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc')
            fig, axs = pitch.grid(endnote_height=0.03, endnote_space=0, figheight=12,
                      title_height=0.06, title_space=0,
                      # Turn off the endnote/title axis. I usually do this after
                      # I am happy with the chart layout and text placement
                      axis=False,
                      grid_height=0.86)
            fig.set_facecolor('#22312b')
            
            # Plot the completed passes
            lc1 = pitch.lines(passes[mask_complete].x, passes[mask_complete].y,
                              passes[mask_complete].end_x, passes[mask_complete].end_y,
                              lw=5, transparent=True, comet=True, label='completed passes',
                              color='#ad993c', ax=axs['pitch'])
            
            # Plot the other passes
            lc2 = pitch.lines(passes[~mask_complete].x, passes[~mask_complete].y,
                              passes[~mask_complete].end_x, passes[~mask_complete].end_y,
                              lw=5, transparent=True, comet=True, label='other passes',
                              color='#ba4f45', ax=axs['pitch'])
            
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            # setup the legend
            legend = axs['pitch'].legend(facecolor='#22312b', handlelength=5, edgecolor='None',
                                         prop=robotto_regular.prop, loc='upper left')
            for text in legend.get_texts():
                text.set_fontsize(25)
            
            # endnote and title
            axs['endnote'].text(1, 0.5, '@SoccerData', va='center', ha='right', fontsize=20,
                                fontproperties=robotto_regular.prop, color='#dee6ea')
            ax_title = axs['title'].text(0.5, 0.5, f'{team1} passes vs {team2}', color='#dee6ea',
                                         va='center', ha='center',
                                         fontproperties=robotto_regular.prop, fontsize=25)
                            
            st.pyplot(fig)
            
        row6_spacer1, row6_1, row6_spacer2 = st.columns((.2, 7.1, .2))
        
        with row6_1:
             st.subheader('Passing Plot')
             
        row7_spacer1, row7_1, row7_spacer2, row7_2, row7_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row7_1:
             st.markdown('A passing plot is a data visualization tool that shows the locations and trajectories of passes on the pitch in a football match. Plotting passes in football is a way of analyzing and visualizing the passing patterns of a team. It involves using data and graphics to show the frequency, direction, distance, and outcome of passes made during a match. Plotting passes can help identify the strengths and weaknesses of a team’s passing network, and reveal the strategies and tactics used by different teams or players. It can help to analyze the spatial aspects of the passing game, such as the distribution, direction, and quality of passes. A passing plot consists of lines. The lines represent the passes. The color of the lines indicates the outcome of the pass.')    

        with row7_2:
            Plot_Passes(events, away_team, home_team)
            
            
            
        def Plot_Passes_Shot(events, TEAM, OPPONENT):
            import matplotlib.pyplot as plt
            from matplotlib import rcParams
            
            from mplsoccer import Pitch, VerticalPitch, FontManager, Sbopen
            
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            df = events
            team1 = TEAM
            team2 = OPPONENT
            df_pass = df.loc[(df.pass_assisted_shot_id.notnull()) & (df.team_name == team1),
                             ['x', 'y', 'end_x', 'end_y', 'pass_assisted_shot_id']]
            
            df_shot = (df.loc[(df.type_name == 'Shot') & (df.team_name == team1),
                              ['id', 'outcome_name', 'shot_statsbomb_xg']]
                       .rename({'id': 'pass_assisted_shot_id'}, axis=1))
            
            df_pass = df_pass.merge(df_shot, how='left').drop('pass_assisted_shot_id', axis=1)
            
            mask_goal = df_pass.outcome_name == 'Goal'
            
            # Setup the pitch
            pitch = VerticalPitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc',
                                  half=True, pad_top=2)
            fig, axs = pitch.grid(endnote_height=0.03, endnote_space=0, figheight=12,
                                  title_height=0.08, title_space=0, axis=False,
                                  grid_height=0.82)
            fig.set_facecolor('#22312b')
            
            # Plot the completed passes
            pitch.lines(df_pass.x, df_pass.y, df_pass.end_x, df_pass.end_y,
                        lw=10, transparent=True, comet=True, cmap='jet',
                        label='pass leading to shot', ax=axs['pitch'])
            
            # Plot the goals
            pitch.scatter(df_pass[mask_goal].end_x, df_pass[mask_goal].end_y, s=700,
                          marker='football', edgecolors='black', c='white', zorder=2,
                          label='goal', ax=axs['pitch'])
            pitch.scatter(df_pass[~mask_goal].end_x, df_pass[~mask_goal].end_y,
                          edgecolors='white', c='#22312b', s=700, zorder=2,
                          label='shot', ax=axs['pitch'])
            
            # endnote and title
            axs['endnote'].text(1, 0.5, '@SoccerData', va='center', ha='right', fontsize=25,
                                fontproperties=robotto_regular.prop, color='#dee6ea')
            axs['title'].text(0.5, 0.5, f'{team1} passes leading to shots \n vs {team2}', color='#dee6ea',
                              va='center', ha='center',
                              fontproperties=robotto_regular.prop, fontsize=25)
            
            # set legend
            legend = axs['pitch'].legend(facecolor='#22312b', edgecolor='None',
                                         loc='lower center', handlelength=4)
            for text in legend.get_texts():
                text.set_fontproperties(robotto_regular.prop)
                text.set_fontsize(25)
            st.pyplot(fig)
        
        row8_spacer1, row8_1, row8_spacer2 = st.columns((.2, 7.1, .2))
        
        with row8_1:
             st.subheader('Passes Leading to Shots')
             
        row9_spacer1, row9_1, row9_spacer2, row9_2, row9_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row9_1:
             st.markdown(' A pass leading to a shot is a data analysis tool that shows the final pass that results in the recipient of the ball having an attempt at goal. It can help to analyze the quality and creativity of the passing game, such as the number and direction of passes leading to shots, and the location of shots. A pass leading to a shot consists of a point and a line. The point represents the location of the shot or goal, and the line represents the direction and distance of the pass.')    

        with row9_2:
            Plot_Passes_Shot(events, away_team, home_team)
            
        def Plot_Pass_Flow(events, TEAM, OPPONENT):
            from matplotlib import rcParams
            import matplotlib.pyplot as plt
            from matplotlib.colors import LinearSegmentedColormap
            
            from mplsoccer import Pitch, FontManager, Sbopen
            
            rcParams['text.color'] = '#c7d5cc'  # set the default text color
            # fontmanager for google font (robotto)
            robotto_regular = FontManager()
            
            df = events
            team1 = TEAM
            team2 = OPPONENT        
            mask_team1 = (df.type_name == 'Pass') & (df.team_name == team1)
            df_pass = df.loc[mask_team1, ['x', 'y', 'end_x', 'end_y', 'outcome_name']]
            mask_complete = df_pass.outcome_name.isnull()
            pitch = Pitch(pitch_type='statsbomb',  line_zorder=2, line_color='#c7d5cc', pitch_color='#22312b')
            bins = (6, 4)
            fig, ax = pitch.draw(figsize=(16, 11), constrained_layout=True, tight_layout=False)
            fig.set_facecolor('#22312b')
            
            # plot the heatmap - darker colors = more passes originating from that square
            bs_heatmap = pitch.bin_statistic(df_pass.x, df_pass.y, statistic='count', bins=bins)
            hm = pitch.heatmap(bs_heatmap, ax=ax, cmap='Reds')
            
            # plot the pass flow map with a custom color map and the arrows scaled by the average pass length
            # the longer the arrow the greater the average pass length in the cell
            grey = LinearSegmentedColormap.from_list('custom cmap', ['#DADADA', 'black'])
            fm = pitch.flow(df_pass.x, df_pass.y, df_pass.end_x, df_pass.end_y, cmap=grey,
                            arrow_type='scale', arrow_length=15, bins=bins, ax=ax)
            
            ax_title = ax.set_title(f'{team1} pass flow map vs {team2}', fontsize=30, pad=-20)
            st.pyplot(fig)
        
        row10_spacer1, row10_1, row10_spacer2 = st.columns((.2, 7.1, .2))
        
        with row10_1:
             st.subheader('Passing Flow')
             
        row11_spacer1, row11_1, row11_spacer2, row11_2, row11_spacer3  = st.columns((.2, 2.3, .4, 4.4, .2))
        
        with row11_1:
             st.markdown("Passing flow in football is a way of describing and illustrating the movement and direction of passes within a team or a match. It can help to analyze the distribution and movement of passes across the field, such as the balance, width, depth, and tempo of passes. It involves using data and arrows to show the sequence and order of passes made by players, and how they change the position and orientation of the ball. Passing flow can help reveal the dynamics and patterns of a team's passing network, and how they create or exploit opportunities. A pass flow consists of arrows and boxes. The arrow direction represents the average pass direction, and the arrow length represents the average pass length, and the boxes represent the frequency of passes in that area.")    

        with row11_2:
            Plot_Pass_Flow(events, away_team, home_team)