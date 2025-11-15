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
    
    st.title('🧑 Player Comparison')
    st.markdown("Welcome to SoccerData's Player Comparison Dashboard.")
    st.write("Whether you want to see how Messi stacks up against Ronaldo, Who scored the most 2022 World Cup Goals, or who played the most, We got you covered.\n \nWe use advanced data visualisation tools and cutting-edge performance indicators, such as expected goals (xG) and expected assists (xA), to give you a deeper insight into the strengths and weaknesses of each player. You can see how each player contributes to their Country's 2022 World Cup journey, and how they rank among their peers.")
    
    selection = option_menu(None, ["GoalKeeping", "Defensive Actions", "Passing", 'Shooting', 'Possesion'], default_index=0, orientation="horizontal")

    if selection == 'GoalKeeping':
            
        with st.expander('Glossary'):
            st.write('90s: Minutes played divided by 90. \n\n PostShotxG: PostShotxG is expected goals based on how likely the goalkeeper is to save the shot. \n\n PostShotxG/SoT: Post-Shot Expected Goals per Shot on Target is expected goals based on how likely the goalkeeper is to save the shot, Higher numbers indicate that shots on target faced are more difficult to stop and more likely to score. \n\n PostShotxG-GaA: Post-Shot Expected Goals minus Goals Allowed, Positive numbers suggest better luck or an above average ability to stop shots. \n\n PSxG-GA/90: Post-Shot Expected Goals minus Goals Allowed per 90 minutes, Positive numbers suggest better luck or an above average ability to stop shots. \n\n CrossStp%: Percentage of crosses into penalty area which were successfully stopped by the goalkeeper. \n\n #OPA: Defensive Actions Outside Penalty Area, Number of defensive actions outside of penalty area. \n\n #OPA/90: Number ofDefensive actions outside of penalty area per 90 minutes.')
        col1, col2, col3 = st.columns(3)
        def get_first_team():
            
            with col1:
                df = pd.read_excel("Data\Adv_GoalK.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose First Team:', (choices))
                
                return option
            
        
        def get_second_team():
            
            with col3:
                df = pd.read_excel("Data\Adv_GoalK.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose Second Team:', (choices))
                
                return option
        
        col4, col5,col6 = st.columns(3)
        
        def get_first_player():
            
            with col4:
                df = pd.read_excel("Data\Adv_GoalK.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == first_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose First Player:', (choices))
                return option
                 
        def get_second_player():
            
            with col6:
                df = pd.read_excel("Data\Adv_GoalK.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == second_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose Second Player:', (choices))
                return option
        
        
        col7, col8, col9 = st.columns(3)
        
        def get_chart():
            
            with col8:
                option = st.selectbox('Choose Chart Type:',('Radar', 'Pizza'))
                return option
        
        
        first_team = get_first_team()
        second_team = get_second_team() 
        first_player = get_first_player()
        second_player = get_second_player()
        chart_type = get_chart()
        
        if chart_type == 'Radar':
            
            from mplsoccer import Radar, FontManager, grid
                 
            URL1 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-Regular.ttf')
            serif_regular = FontManager(URL1)
            URL2 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-ExtraLight.ttf')
            serif_extra_light = FontManager(URL2)
            URL3 = ('https://raw.githubusercontent.com/google/fonts/main/ofl/rubikmonoone/'
                    'RubikMonoOne-Regular.ttf')
            rubik_regular = FontManager(URL3)
            URL4 = 'https://raw.githubusercontent.com/googlefonts/roboto/main/src/hinted/Roboto-Thin.ttf'
            robotto_thin = FontManager(URL4)
            URL5 = ('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                    'RobotoSlab%5Bwght%5D.ttf')
            robotto_bold = FontManager(URL5)

            #read in the data
            df = pd.read_excel("Data/Adv_GoalK.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/GoalK.xlsx", header = 1 , index_col=None) 
            df['GA90'] = df2['GA90'].values
            df['Save%'] = df2['Save%'].values
            df['CS%'] = df2['CS%'].values

            df = df.drop(['Pos','Squad','Age','Born','PKA', 'FK', 'CK', 'OG', 'Cmp', 'Att.1', 'Att.2', 'Thr', 'Att','Cmp%', 'Launch%', 'Launch%.1', "AvgLen","AvgLen.1",'Opp',"Stp", "AvgDist"],axis=1)
            df.columns = ['Player',"90s", "GoalsAllowed", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "GoalsAllowed/90", "Save%", "CS%"]
            cols = ['Player',"90s", "GoalsAllowed", "GoalsAllowed/90", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "Save%", "CS%"]
            df = df[cols]
            df = df.replace(np.nan,0)

            #get parameters
            params = list(df.columns)
            params = params[1:]

            low = []
            high = []
            for x in params:
                low.append(min(df[params][x]))
                
                high.append(max(df[params][x]))
                
            lower_is_better = ["GoalsAllowed", "GoalsAllowed/90"]
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            a_values = a_values[1:]
            b_values = b_values[1:]

            radar = Radar(params, low, high,
                          lower_is_better = lower_is_better,
                          # whether to round any of the labels to integers instead of decimal places
                          round_int=[False]*len(params),
                          num_rings=6,  # the number of concentric circles (excluding center circle)
                          # if the ring_width is more than the center_circle_radius then
                          # the center circle radius will be wider than the width of the concentric circles
                          ring_width=1, center_circle_radius=1)

            # creating the figure using the grid function from mplsoccer:
            fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                            title_space=0, endnote_space=0, grid_key='radar', axis=False)

            # plot radar
            radar.setup_axis(ax=axs['radar'] ,facecolor='black')  # format axis as a radar
            rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#28252c', edgecolor='#39353f')
            radar_output = radar.draw_radar_compare(a_values, b_values, ax=axs['radar'],
                                                    kwargs_radar={'facecolor': '#c80000', 'alpha': 0.65},
                                                    kwargs_compare={'facecolor': '#0000c8', 'alpha': 0.45})
            radar_poly, radar_poly2, vertices1, vertices2 = radar_output
            range_labels = radar.draw_range_labels(ax=axs['radar'], fontsize=25, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            param_labels = radar.draw_param_labels(ax=axs['radar'], fontsize=25, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                                 c='#c80000', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)
            axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                                 c='#0000c8', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)

            # adding the endnote and title text (these axes range from 0-1, i.e. 0, 0 is the bottom left)
            # Note we are slightly offsetting the text from the edges by 0.01 (1%, e.g. 0.99)
            endnote_text = axs['endnote'].text(0.99, 0.5, 'Data Source: StatsBomb', fontsize=15, color = '#fcfcfc',
                                               fontproperties=robotto_thin.prop, ha='right', va='center')
            title1_text = axs['title'].text(0.01, 0.65, first_player, fontsize=25, color='#c80000',
                                            fontproperties=robotto_bold.prop, ha='left', va='center')
            title2_text = axs['title'].text(0.01, 0.25, first_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='left', va='center', color='#c80000')
            title3_text = axs['title'].text(0.99, 0.65, second_player, fontsize=25,
                                            fontproperties=robotto_bold.prop,
                                            ha='right', va='center', color='#0000c8')
            title4_text = axs['title'].text(0.99, 0.25, second_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='right', va='center', color='#0000c8')
            fig.set_facecolor('#000000')
            
            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)
            
            
        elif chart_type == 'Pizza':
            
            from highlight_text import fig_text
            from mplsoccer import PyPizza, FontManager

            font_normal = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto%5Bwdth,wght%5D.ttf')
            font_italic = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto-Italic%5Bwdth,wght%5D.ttf')
            font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                                    'RobotoSlab%5Bwght%5D.ttf')

            #read in the data
            df = pd.read_excel("Data/Adv_GoalK.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/GoalK.xlsx", header = 1 , index_col=None) 
            df['GA90'] = df2['GA90'].values
            df['Save%'] = df2['Save%'].values
            df['CS%'] = df2['CS%'].values

            df = df.drop(['Pos','Squad','Age','Born','PKA', 'FK', 'CK', 'OG', 'Cmp', 'Att.1', 'Att.2', 'Thr', 'Att','Cmp%', 'Launch%', 'Launch%.1', "AvgLen","AvgLen.1",'Opp',"Stp", "AvgDist"],axis=1)
            df.columns = ['Player',"90s", "GoalsAllowed", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "GoalsAllowed/90", "Save%", "CS%"]
            cols = ['Player',"90s", "GoalsAllowed", "GoalsAllowed/90", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "Save%", "CS%"]
            df = df[cols]
            df = df.replace(np.nan,0)

            #get parameters
            params = list(df.columns)
            params = params[1:]

            min_range = []
            max_range = []
            for x in params:
                min_range.append(min(df[params][x]))
                
                max_range.append(max(df[params][x]))
                
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            values = a_values[1:]
            values_2 = b_values[1:]

            # pass True in that parameter-index whose values are to be adjusted
            # here True values are passed for "Pressure Regains", "pAdj Tackles" params
            params_offset = [
                True, True, True, True, True,True,
                True, True, True, True, True,True
            ]

            
            # instantiate PyPizza class
            baker = PyPizza(
                params=params,
                min_range=min_range,        # min range values
                max_range=max_range,        # max range values
                background_color="#000000", straight_line_color="#000000",
                last_circle_color="#000000", last_circle_lw=2.5, other_circle_lw=0,
                other_circle_color="#000000", straight_line_lw=2.5
            )
            
            # plot pizza
            fig, ax = baker.make_pizza(
                values,                     # list of values
                compare_values=values_2,    # passing comparison values
                figsize=(15,15),             # adjust figsize according to your need
                color_blank_space="same",   # use same color to fill blank space
                blank_alpha=0.2,            # alpha for blank-space colors
                param_location=110,         # where the parameters will be added
                kwargs_slices=dict(
                    facecolor="#c80000", edgecolor="#000000",
                    zorder=1, linewidth=2
                ),                          # values to be used when plotting slices
                kwargs_compare=dict(
                    facecolor="#0000c8", edgecolor="#222222", zorder=3, linewidth=2,
                ),                          # values to be used when plotting comparison slices
                kwargs_params=dict(
                    color="#F2F2F2", fontsize=23, zorder=5,
                    fontproperties=font_normal.prop, va="center"
                ),                          # values to be used when adding parameter
                kwargs_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#c80000",
                        boxstyle="round,pad=0.2", lw=2
                    )
                ),                           # values to be used when adding parameter-values
                kwargs_compare_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#0000c8",
                        boxstyle="round,pad=0.2", lw=2
                    )
                )                            # values to be used when adding comparison-values
            )
            
            
            # adjust the texts
            # to adjust text for comparison-values-text pass adj_comp_values=True
            baker.adjust_texts(params_offset, offset=-0.18)

            # add title
            fig_text(
                0.51, 1, f"<{first_player}> vs <{second_player}>",
                size=25, fig=fig,
                highlight_textprops=[{"color": '#c80000'}, {"color": '#0000c8'}],
                ha="center", fontproperties=font_bold.prop, color="#F2F2F2"
            )

            # add credits
            CREDIT_1 = "Data Source: StatsBomb"
            fig.text(
                0.95, 0.005, f"{CREDIT_1}", size=15,
                fontproperties=font_italic.prop, color="#F2F2F2",
                ha="right"
            )

            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)   
            
            
            
        df = pd.read_excel("Data/Adv_GoalK.xlsx", header = 1 , index_col=None)
        df2 = pd.read_excel("Data/GoalK.xlsx", header = 1 , index_col=None) 
       
        df['GA90'] = df2['GA90'].values
        df['Save%'] = df2['Save%'].values
        df['CS%'] = df2['CS%'].values
        
        df = df.drop(['Pos','Squad','Age','Born','PKA', 'FK', 'CK', 'OG', 'Cmp', 'Att.1', 'Att.2', 'Thr', 'Att','Cmp%', 'Launch%', 'Launch%.1', "AvgLen","AvgLen.1",'Opp',"Stp", "AvgDist"],axis=1)
        df.columns = ['Player',"90s", "GoalsAllowed", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "GoalsAllowed/90", "Save%", "CS%"]
        cols = ['Player',"90s", "GoalsAllowed", "GoalsAllowed/90", "PostShotxG", "PostShotxG/SoT", "PostShotxG-GA", "PSxg-GA/90", "CrossStp%", "#OPA", "#OPA/90", "Save%", "CS%"]
        df = df[cols]
        df = df.replace(np.nan,0)
        
        df = df[(df['Player']== first_player) | (df['Player']== second_player)]
        
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_side_bar()
        gb.configure_pagination(enabled = True)
        gridOptions = gb.build()

        AgGrid(df, gridOptions=gridOptions,fit_columns_on_grid_load = True )
        
        
    elif selection == "Defensive Actions":
        
        with st.expander('Glossary'):
            st.write("90s: Minutes played divided by 90. \n\n Tackle Win%: Percentage of dribblers tackled, Dribblers tackled divided by number of attempts to challenge an opposing dribbler. \n\n Errors: Mistakes leading to an opponent's shot. \n\n Recoveries: Ball Recoveries, Number of loose balls recovered. \n\n Air Win%: Percentage of aerials won.")
        col1, col2, col3 = st.columns(3)
        def get_first_team():
            
            with col1:
                df = pd.read_excel("Data\Def_Act.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose First Team:', (choices))
                
                return option
            
        
        def get_second_team():
            
            with col3:
                df = pd.read_excel("Data\Def_Act.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose Second Team:', (choices))
                
                return option
        
        col4, col5,col6 = st.columns(3)
        
        def get_first_player():
            
            with col4:
                df = pd.read_excel("Data\Def_Act.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == first_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose First Player:', (choices))
                return option
                 
        def get_second_player():
            
            with col6:
                df = pd.read_excel("Data\Def_Act.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == second_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose Second Player:', (choices))
                return option
        
        
        col7, col8, col9 = st.columns(3)
        
        def get_chart():
            
            with col8:
                option = st.selectbox('Choose Chart Type:',('Radar', 'Pizza'))
                return option
        
        
        first_team = get_first_team()
        second_team = get_second_team() 
        first_player = get_first_player()
        second_player = get_second_player()
        chart_type = get_chart()
        
        if chart_type == 'Radar':
            
            from mplsoccer import Radar, FontManager, grid
                 
            URL1 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-Regular.ttf')
            serif_regular = FontManager(URL1)
            URL2 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-ExtraLight.ttf')
            serif_extra_light = FontManager(URL2)
            URL3 = ('https://raw.githubusercontent.com/google/fonts/main/ofl/rubikmonoone/'
                    'RubikMonoOne-Regular.ttf')
            rubik_regular = FontManager(URL3)
            URL4 = 'https://raw.githubusercontent.com/googlefonts/roboto/main/src/hinted/Roboto-Thin.ttf'
            robotto_thin = FontManager(URL4)
            URL5 = ('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                    'RobotoSlab%5Bwght%5D.ttf')
            robotto_bold = FontManager(URL5)

            #read in the data
            df = pd.read_excel("Data/Def_Act.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/Misc.xlsx", header = 1 , index_col=None) 
            df['Recoveries'] = df2['Recov'].values
            df['Air Win%'] = df2['Won%'].values

            df = df.drop(['Pos','Squad','Age','Born','Def 3rd', 'Mid 3rd', 'Att 3rd', 'Tkl.1', 'Att', 'Sh', 'Pass', 'Tkl+Int'],axis=1)
            df.columns = ['Player',"90s", "Tackles", "Tackles Won", "Tackle Win%", "Tackles Lost", "Blocks", "Interceptions", "Clearances", "Errors", "Recoveries", "Air Win%"]
            df = df.replace(np.nan,0)
            
            #get parameters
            params = list(df.columns)
            params = params[1:]

            low = []
            high = []
            for x in params:
                low.append(min(df[params][x]))
                
                high.append(max(df[params][x]))
                
            lower_is_better = ["Tackles Lost", "Errors"]
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            a_values = a_values[1:]
            b_values = b_values[1:]

            radar = Radar(params, low, high,
                          lower_is_better = lower_is_better,
                          # whether to round any of the labels to integers instead of decimal places
                          round_int=[False]*len(params),
                          num_rings=6,  # the number of concentric circles (excluding center circle)
                          # if the ring_width is more than the center_circle_radius then
                          # the center circle radius will be wider than the width of the concentric circles
                          ring_width=1, center_circle_radius=1)

            # creating the figure using the grid function from mplsoccer:
            fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                            title_space=0, endnote_space=0, grid_key='radar', axis=False)

            # plot radar
            radar.setup_axis(ax=axs['radar'] ,facecolor='black')  # format axis as a radar
            rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#28252c', edgecolor='#39353f')
            radar_output = radar.draw_radar_compare(a_values, b_values, ax=axs['radar'],
                                                    kwargs_radar={'facecolor': '#c80000', 'alpha': 0.65},
                                                    kwargs_compare={'facecolor': '#0000c8', 'alpha': 0.45})
            radar_poly, radar_poly2, vertices1, vertices2 = radar_output
            range_labels = radar.draw_range_labels(ax=axs['radar'], fontsize=25, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            param_labels = radar.draw_param_labels(ax=axs['radar'], fontsize=25, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                                 c='#c80000', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)
            axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                                 c='#0000c8', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)

            # adding the endnote and title text (these axes range from 0-1, i.e. 0, 0 is the bottom left)
            # Note we are slightly offsetting the text from the edges by 0.01 (1%, e.g. 0.99)
            endnote_text = axs['endnote'].text(0.99, 0.5, 'Data Source: StatsBomb', fontsize=15, color = '#fcfcfc',
                                               fontproperties=robotto_thin.prop, ha='right', va='center')
            title1_text = axs['title'].text(0.01, 0.65, first_player, fontsize=25, color='#c80000',
                                            fontproperties=robotto_bold.prop, ha='left', va='center')
            title2_text = axs['title'].text(0.01, 0.25, first_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='left', va='center', color='#c80000')
            title3_text = axs['title'].text(0.99, 0.65, second_player, fontsize=25,
                                            fontproperties=robotto_bold.prop,
                                            ha='right', va='center', color='#0000c8')
            title4_text = axs['title'].text(0.99, 0.25, second_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='right', va='center', color='#0000c8')
            fig.set_facecolor('#000000')
            
            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)
            
            
        elif chart_type == 'Pizza':
            
            from highlight_text import fig_text
            from mplsoccer import PyPizza, FontManager

            font_normal = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto%5Bwdth,wght%5D.ttf')
            font_italic = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto-Italic%5Bwdth,wght%5D.ttf')
            font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                                    'RobotoSlab%5Bwght%5D.ttf')

            #read in the data
            df = pd.read_excel("Data/Def_Act.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/Misc.xlsx", header = 1 , index_col=None) 
            df['Recoveries'] = df2['Recov'].values
            df['Air Win%'] = df2['Won%'].values
        
            df = df.drop(['Pos','Squad','Age','Born','Def 3rd', 'Mid 3rd', 'Att 3rd', 'Tkl.1', 'Att', 'Sh', 'Pass', 'Tkl+Int'],axis=1)
            df.columns = ['Player',"90s", "Tackles", "Tackles Won", "Tackle Win%", "Tackles Lost", "Blocks", "Interceptions", "Clearances", "Errors", "Recoveries", "Air Win%"]
            df = df.replace(np.nan,0)

            #get parameters
            params = list(df.columns)
            params = params[1:]

            min_range = []
            max_range = []
            for x in params:
                min_range.append(min(df[params][x]))
                
                max_range.append(max(df[params][x]))
                
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            values = a_values[1:]
            values_2 = b_values[1:]

            # pass True in that parameter-index whose values are to be adjusted
            # here True values are passed for "Pressure Regains", "pAdj Tackles" params
            params_offset = [
                True, True, True, True, True,True,
                True, True, True, True, True
            ]

            
            # instantiate PyPizza class
            baker = PyPizza(
                params=params,
                min_range=min_range,        # min range values
                max_range=max_range,        # max range values
                background_color="#000000", straight_line_color="#000000",
                last_circle_color="#000000", last_circle_lw=2.5, other_circle_lw=0,
                other_circle_color="#000000", straight_line_lw=2.5
            )
            
            # plot pizza
            fig, ax = baker.make_pizza(
                values,                     # list of values
                compare_values=values_2,    # passing comparison values
                figsize=(15,15),             # adjust figsize according to your need
                color_blank_space="same",   # use same color to fill blank space
                blank_alpha=0.2,            # alpha for blank-space colors
                param_location=110,         # where the parameters will be added
                kwargs_slices=dict(
                    facecolor="#c80000", edgecolor="#000000",
                    zorder=1, linewidth=2
                ),                          # values to be used when plotting slices
                kwargs_compare=dict(
                    facecolor="#0000c8", edgecolor="#222222", zorder=3, linewidth=2,
                ),                          # values to be used when plotting comparison slices
                kwargs_params=dict(
                    color="#F2F2F2", fontsize=23, zorder=5,
                    fontproperties=font_normal.prop, va="center"
                ),                          # values to be used when adding parameter
                kwargs_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#c80000",
                        boxstyle="round,pad=0.2", lw=2
                    )
                ),                           # values to be used when adding parameter-values
                kwargs_compare_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#0000c8",
                        boxstyle="round,pad=0.2", lw=2
                    )
                )                            # values to be used when adding comparison-values
            )
            
            
            # adjust the texts
            # to adjust text for comparison-values-text pass adj_comp_values=True
            baker.adjust_texts(params_offset, offset=-0.18)

            # add title
            fig_text(
                0.51, 1, f"<{first_player}> vs <{second_player}>",
                size=25, fig=fig,
                highlight_textprops=[{"color": '#c80000'}, {"color": '#0000c8'}],
                ha="center", fontproperties=font_bold.prop, color="#F2F2F2"
            )

            # add credits
            CREDIT_1 = "Data Source: StatsBomb"
            fig.text(
                0.95, 0.005, f"{CREDIT_1}", size=15,
                fontproperties=font_italic.prop, color="#F2F2F2",
                ha="right"
            )

            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)   
            
            
        
        #read in the data
        df = pd.read_excel("Data/Def_Act.xlsx", header = 1 , index_col=None)
        df2 = pd.read_excel("Data/Misc.xlsx", header = 1 , index_col=None) 
        df['Recoveries'] = df2['Recov'].values
        df['Air Win%'] = df2['Won%'].values
    
        df = df.drop(['Pos','Squad','Age','Born','Def 3rd', 'Mid 3rd', 'Att 3rd', 'Tkl.1', 'Att', 'Sh', 'Pass', 'Tkl+Int'],axis=1)
        df.columns = ['Player',"90s", "Tackles", "Tackles Won", "Tackle Win%", "Tackles Lost", "Blocks", "Interceptions", "Clearances", "Errors", "Recoveries", "Air Win%"]
        df = df.replace(np.nan,0)
        df = df[(df['Player']== first_player) | (df['Player']== second_player)]
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_side_bar()
        gb.configure_pagination(enabled = True)
        gridOptions = gb.build()

        AgGrid(df, gridOptions=gridOptions,fit_columns_on_grid_load = True )
        
        
    elif selection == "Passing":
        
        with st.expander('Glossary'):
            st.write("90s: Minutes played divided by 90. \n\n Progressive Distance: Total distance, in yards, that completed passes have traveled towards the opponent's goal. Note: Passes away from opponent's goal are counted as zero progressive yards. \n\n Expected Assisted Goals: xG which follows a pass that assists a shot. \n\n Expected Assists: The likelihood each completed pass becomes a goal assists, given the pass type, phase of play, location and distance. \n\n Key Passes: Passes that directly lead to a shot (assisted shots). \n\n  Final Third Passes: Completed passes that enter the 1/3 of the pitch closest to the goal. \n\n Penalty Area Passes: Completed passes into the 18-yard box. \n\n Penalty Area Crosses: Completed crosses into the 18-yard box. \n\n Progressive Passes: Completed passes that move the ball towards the opponent's goal line at least 10 yards from its furthest point in the last six passes, or any completed pass into the penalty area. Excludes passes from the defending 40% of the pitch. \n\n Shot-Creating Actions: The two offensive actions directly leading to a shot, such as passes, take-ons and drawing fouls. Note: A single player can receive credit for multiple actions and the shot-taker can also receive credit.\n\n Goal-Creating Actions: The two offensive actions directly leading to a goal, such as passes, take-ons and drawing fouls. Note: A single player can receive credit for multiple actions and the shot-taker can also receive credit.")
        col1, col2, col3 = st.columns(3)
        def get_first_team():
            
            with col1:
                df = pd.read_excel("Data\Pass.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose First Team:', (choices))
                
                return option
            
        
        def get_second_team():
            
            with col3:
                df = pd.read_excel("Data\Pass.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose Second Team:', (choices))
                
                return option
        
        col4, col5,col6 = st.columns(3)
        
        def get_first_player():
            
            with col4:
                df = pd.read_excel("Data\Pass.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == first_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose First Player:', (choices))
                return option
                 
        def get_second_player():
            
            with col6:
                df = pd.read_excel("Data\Pass.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == second_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose Second Player:', (choices))
                return option
        
        
        col7, col8, col9 = st.columns(3)
        
        def get_chart():
            
            with col8:
                option = st.selectbox('Choose Chart Type:',('Radar', 'Pizza'))
                return option
        
        
        first_team = get_first_team()
        second_team = get_second_team() 
        first_player = get_first_player()
        second_player = get_second_player()
        chart_type = get_chart()
        
        if chart_type == 'Radar':
            
            from mplsoccer import Radar, FontManager, grid
                 
            URL1 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-Regular.ttf')
            serif_regular = FontManager(URL1)
            URL2 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-ExtraLight.ttf')
            serif_extra_light = FontManager(URL2)
            URL3 = ('https://raw.githubusercontent.com/google/fonts/main/ofl/rubikmonoone/'
                    'RubikMonoOne-Regular.ttf')
            rubik_regular = FontManager(URL3)
            URL4 = 'https://raw.githubusercontent.com/googlefonts/roboto/main/src/hinted/Roboto-Thin.ttf'
            robotto_thin = FontManager(URL4)
            URL5 = ('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                    'RobotoSlab%5Bwght%5D.ttf')
            robotto_bold = FontManager(URL5)

            #read in the data
            df = pd.read_excel("Data/Pass.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/Goal_Create.xlsx", header = 1 , index_col=None) 
            df['Shot-Creating Actions'] = df2['SCA'].values
            df['SCA/90'] = df2['SCA90'].values
            df['Goal-Creating Actions'] = df2['GCA'].values
            df['GCA/90'] = df2['GCA90'].values

            df = df.drop(['Pos','Squad','Age','Born','Cmp.1', 'Att.1', 'Cmp%.1', 'Cmp.2', 'Att.2', 'Cmp%.2', 'Cmp.3', 'Att.3', 'Cmp%.3',],axis=1)
            df.columns = ['Player',"90s", "Completed Passes", "Attempted Passes", "Pass Complete%", "Total Distance", "Progressive Distance", "Assists", "Expected Assisted Goals", "Expected Assists", "Assists - xAG", "Key Passes", "Final Third Passes", 'Penalty Area Passes', 'Penalty Area Crosses', 'Progressive Passes','Shot-Creating Actions','SCA/90','Goal-Creating Actions','GCA/90']
            df = df.replace(np.nan,0)
            
            #get parameters
            params = list(df.columns)
            params = params[1:]

            low = []
            high = []
            for x in params:
                low.append(min(df[params][x]))
                
                high.append(max(df[params][x]))
                
            lower_is_better = ["Tackles Lost", "Errors"]
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            a_values = a_values[1:]
            b_values = b_values[1:]

            radar = Radar(params, low, high,
                          lower_is_better = lower_is_better,
                          # whether to round any of the labels to integers instead of decimal places
                          round_int=[False]*len(params),
                          num_rings=6,  # the number of concentric circles (excluding center circle)
                          # if the ring_width is more than the center_circle_radius then
                          # the center circle radius will be wider than the width of the concentric circles
                          ring_width=1, center_circle_radius=1)

            # creating the figure using the grid function from mplsoccer:
            fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                            title_space=0, endnote_space=0, grid_key='radar', axis=False)

            # plot radar
            radar.setup_axis(ax=axs['radar'] ,facecolor='black')  # format axis as a radar
            rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#28252c', edgecolor='#39353f')
            radar_output = radar.draw_radar_compare(a_values, b_values, ax=axs['radar'],
                                                    kwargs_radar={'facecolor': '#c80000', 'alpha': 0.65},
                                                    kwargs_compare={'facecolor': '#0000c8', 'alpha': 0.45})
            radar_poly, radar_poly2, vertices1, vertices2 = radar_output
            range_labels = radar.draw_range_labels(ax=axs['radar'], fontsize=12, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            param_labels = radar.draw_param_labels(ax=axs['radar'], fontsize=18, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                                 c='#c80000', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)
            axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                                 c='#0000c8', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)

            # adding the endnote and title text (these axes range from 0-1, i.e. 0, 0 is the bottom left)
            # Note we are slightly offsetting the text from the edges by 0.01 (1%, e.g. 0.99)
            endnote_text = axs['endnote'].text(0.99, 0.5, 'Data Source: StatsBomb', fontsize=15, color = '#fcfcfc',
                                               fontproperties=robotto_thin.prop, ha='right', va='center')
            title1_text = axs['title'].text(0.01, 0.65, first_player, fontsize=25, color='#c80000',
                                            fontproperties=robotto_bold.prop, ha='left', va='center')
            title2_text = axs['title'].text(0.01, 0.25, first_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='left', va='center', color='#c80000')
            title3_text = axs['title'].text(0.99, 0.65, second_player, fontsize=25,
                                            fontproperties=robotto_bold.prop,
                                            ha='right', va='center', color='#0000c8')
            title4_text = axs['title'].text(0.99, 0.25, second_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='right', va='center', color='#0000c8')
            fig.set_facecolor('#000000')
            
            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)
            
            
        elif chart_type == 'Pizza':
            
            from highlight_text import fig_text
            from mplsoccer import PyPizza, FontManager

            font_normal = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto%5Bwdth,wght%5D.ttf')
            font_italic = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto-Italic%5Bwdth,wght%5D.ttf')
            font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                                    'RobotoSlab%5Bwght%5D.ttf')

            #read in the data
            df = pd.read_excel("Data/Pass.xlsx", header = 1 , index_col=None)
            df2 = pd.read_excel("Data/Goal_Create.xlsx", header = 1 , index_col=None) 
            df['Shot-Creating Actions'] = df2['SCA'].values
            df['SCA/90'] = df2['SCA90'].values
            df['Goal-Creating Actions'] = df2['GCA'].values
            df['GCA/90'] = df2['GCA90'].values

            df = df.drop(['Pos','Squad','Age','Born','Cmp.1', 'Att.1', 'Cmp%.1', 'Cmp.2', 'Att.2', 'Cmp%.2', 'Cmp.3', 'Att.3', 'Cmp%.3',],axis=1)
            df.columns = ['Player',"90s", "Completed Passes", "Attempted Passes", "Pass Complete%", "Total Distance", "Progressive Distance", "Assists", "Expected Assisted Goals", "Expected Assists", "Assists - xAG", "Key Passes", "Final Third Passes", 'Penalty Area Passes', 'Penalty Area Crosses', 'Progressive Passes','Shot-Creating Actions','SCA/90','Goal-Creating Actions','GCA/90']
            df = df.replace(np.nan,0)
          
            #get parameters
            params = list(df.columns)
            params = params[1:]

            min_range = []
            max_range = []
            for x in params:
                min_range.append(min(df[params][x]))
                
                max_range.append(max(df[params][x]))
                
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            values = a_values[1:]
            values_2 = b_values[1:]

            # pass True in that parameter-index whose values are to be adjusted
            # here True values are passed for "Pressure Regains", "pAdj Tackles" params
            params_offset = [
                True, True, True, True, True,
                True, True, True, True, True,
                True, True, True, True, True,
                True, True, True, True
            ]

            
            # instantiate PyPizza class
            baker = PyPizza(
                params=params,
                min_range=min_range,        # min range values
                max_range=max_range,        # max range values
                background_color="#000000", straight_line_color="#000000",
                last_circle_color="#000000", last_circle_lw=2.5, other_circle_lw=0,
                other_circle_color="#000000", straight_line_lw=2.5
            )
            
            # plot pizza
            fig, ax = baker.make_pizza(
                values,                     # list of values
                compare_values=values_2,    # passing comparison values
                figsize=(15,15),             # adjust figsize according to your need
                color_blank_space="same",   # use same color to fill blank space
                blank_alpha=0.2,            # alpha for blank-space colors
                param_location=110,         # where the parameters will be added
                kwargs_slices=dict(
                    facecolor="#c80000", edgecolor="#000000",
                    zorder=1, linewidth=2
                ),                          # values to be used when plotting slices
                kwargs_compare=dict(
                    facecolor="#0000c8", edgecolor="#222222", zorder=3, linewidth=2,
                ),                          # values to be used when plotting comparison slices
                kwargs_params=dict(
                    color="#F2F2F2", fontsize=13, zorder=5,
                    fontproperties=font_normal.prop, va="center"
                ),                          # values to be used when adding parameter
                kwargs_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#c80000",
                        boxstyle="round,pad=0.2", lw=2
                    )
                ),                           # values to be used when adding parameter-values
                kwargs_compare_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#0000c8",
                        boxstyle="round,pad=0.2", lw=2
                    )
                )                            # values to be used when adding comparison-values
            )
            
            
            # adjust the texts
            # to adjust text for comparison-values-text pass adj_comp_values=True
            baker.adjust_texts(params_offset, offset=-0.05)

            # add title
            fig_text(
                0.51, 1, f"<{first_player}> vs <{second_player}>",
                size=25, fig=fig,
                highlight_textprops=[{"color": '#c80000'}, {"color": '#0000c8'}],
                ha="center", fontproperties=font_bold.prop, color="#F2F2F2"
            )

            # add credits
            CREDIT_1 = "Data Source: StatsBomb"
            fig.text(
                0.95, 0.005, f"{CREDIT_1}", size=15,
                fontproperties=font_italic.prop, color="#F2F2F2",
                ha="right"
            )

            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)   
            
            
        
        #read in the data
        df = pd.read_excel("Data/Pass.xlsx", header = 1 , index_col=None)
        df2 = pd.read_excel("Data/Goal_Create.xlsx", header = 1 , index_col=None) 
        df['Shot-Creating Actions'] = df2['SCA'].values
        df['SCA/90'] = df2['SCA90'].values
        df['Goal-Creating Actions'] = df2['GCA'].values
        df['GCA/90'] = df2['GCA90'].values

        df = df.drop(['Pos','Squad','Age','Born','Cmp.1', 'Att.1', 'Cmp%.1', 'Cmp.2', 'Att.2', 'Cmp%.2', 'Cmp.3', 'Att.3', 'Cmp%.3',],axis=1)
        df.columns = ['Player',"90s", "Completed Passes", "Attempted Passes", "Pass Complete%", "Total Distance", "Progressive Distance", "Assists", "Expected Assisted Goals", "Expected Assists", "Assists - xAG", "Key Passes", "Final Third Passes", 'Penalty Area Passes', 'Penalty Area Crosses', 'Progressive Passes','Shot-Creating Actions','SCA/90','Goal-Creating Actions','GCA/90']
        df = df.replace(np.nan,0)
     
        df = df[(df['Player']== first_player) | (df['Player']== second_player)]
    
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_side_bar()
        gb.configure_pagination(enabled = True)
        gridOptions = gb.build()

        AgGrid(df, gridOptions=gridOptions,fit_columns_on_grid_load = True )
        
        
    elif selection == 'Shooting':
        
        with st.expander('Glossary'):
            st.write("90s: Minutes played divided by 90. \n\n SoT: Shots on target. \n\n SoT%: Percentage of shots that are on target. \n\n npxG: Non-Penalty Expected Goals. \n\n npGoals-xG: Non-Penalty Goals minus Non-Penalty Expected Goals")
        col1, col2, col3 = st.columns(3)
        def get_first_team():
            
            with col1:
                df = pd.read_excel("Data\Shots.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose First Team:', (choices))
                
                return option
            
        
        def get_second_team():
            
            with col3:
                df = pd.read_excel("Data\Shots.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose Second Team:', (choices))
                
                return option
        
        col4, col5,col6 = st.columns(3)
        
        def get_first_player():
            
            with col4:
                df = pd.read_excel("Data\Shots.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == first_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose First Player:', (choices))
                return option
                 
        def get_second_player():
            
            with col6:
                df = pd.read_excel("Data\Shots.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == second_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose Second Player:', (choices))
                return option
        
        
        col7, col8, col9 = st.columns(3)
        
        def get_chart():
            
            with col8:
                option = st.selectbox('Choose Chart Type:',('Radar', 'Pizza'))
                return option
        
        
        first_team = get_first_team()
        second_team = get_second_team() 
        first_player = get_first_player()
        second_player = get_second_player()
        chart_type = get_chart()
        
        if chart_type == 'Radar':
            
            from mplsoccer import Radar, FontManager, grid
                 
            URL1 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-Regular.ttf')
            serif_regular = FontManager(URL1)
            URL2 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-ExtraLight.ttf')
            serif_extra_light = FontManager(URL2)
            URL3 = ('https://raw.githubusercontent.com/google/fonts/main/ofl/rubikmonoone/'
                    'RubikMonoOne-Regular.ttf')
            rubik_regular = FontManager(URL3)
            URL4 = 'https://raw.githubusercontent.com/googlefonts/roboto/main/src/hinted/Roboto-Thin.ttf'
            robotto_thin = FontManager(URL4)
            URL5 = ('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                    'RobotoSlab%5Bwght%5D.ttf')
            robotto_bold = FontManager(URL5)

            #read in the data
            df = pd.read_excel("Data/Shots.xlsx", header = 1 , index_col=None)    

            df = df.drop(['Pos','Squad','Age','Born','FK', 'PK', 'PKatt'],axis=1)
            df.columns = ['Player',"90s", "Goals", "Shots", "Shots on Target", "SoT%", "Shots/90", "SoT/90", "Goals/Shot", "Goals/SoT", "Avg Shot Distance", "Expected Goals", 'Non-Penalty xG', 'npxG/Shot', 'Goals - xG', 'npGoals - npxG']
            df = df.replace(np.nan,0)
            
            #get parameters
            params = list(df.columns)
            params = params[1:]

            low = []
            high = []
            for x in params:
                low.append(min(df[params][x]))
                
                high.append(max(df[params][x]))
                
            high[5] = 10.0
            high[6] = 5.0
            high[9] = 40.0
            high[12] = 0.6
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            a_values = a_values[1:]
            b_values = b_values[1:]

            radar = Radar(params, low, high,
                          # whether to round any of the labels to integers instead of decimal places
                          round_int=[False]*len(params),
                          num_rings=6,  # the number of concentric circles (excluding center circle)
                          # if the ring_width is more than the center_circle_radius then
                          # the center circle radius will be wider than the width of the concentric circles
                          ring_width=1, center_circle_radius=1)

            # creating the figure using the grid function from mplsoccer:
            fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                            title_space=0, endnote_space=0, grid_key='radar', axis=False)

            # plot radar
            radar.setup_axis(ax=axs['radar'] ,facecolor='black')  # format axis as a radar
            rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#28252c', edgecolor='#39353f')
            radar_output = radar.draw_radar_compare(a_values, b_values, ax=axs['radar'],
                                                    kwargs_radar={'facecolor': '#c80000', 'alpha': 0.65},
                                                    kwargs_compare={'facecolor': '#0000c8', 'alpha': 0.45})
            radar_poly, radar_poly2, vertices1, vertices2 = radar_output
            range_labels = radar.draw_range_labels(ax=axs['radar'], fontsize=20, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            param_labels = radar.draw_param_labels(ax=axs['radar'], fontsize=20, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                                 c='#c80000', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)
            axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                                 c='#0000c8', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)

            # adding the endnote and title text (these axes range from 0-1, i.e. 0, 0 is the bottom left)
            # Note we are slightly offsetting the text from the edges by 0.01 (1%, e.g. 0.99)
            endnote_text = axs['endnote'].text(0.99, 0.5, 'Data Source: StatsBomb', fontsize=15, color = '#fcfcfc',
                                               fontproperties=robotto_thin.prop, ha='right', va='center')
            title1_text = axs['title'].text(0.01, 0.65, first_player, fontsize=25, color='#c80000',
                                            fontproperties=robotto_bold.prop, ha='left', va='center')
            title2_text = axs['title'].text(0.01, 0.25, first_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='left', va='center', color='#c80000')
            title3_text = axs['title'].text(0.99, 0.65, second_player, fontsize=25,
                                            fontproperties=robotto_bold.prop,
                                            ha='right', va='center', color='#0000c8')
            title4_text = axs['title'].text(0.99, 0.25, second_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='right', va='center', color='#0000c8')
            fig.set_facecolor('#000000')
            
            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)
            
            
        elif chart_type == 'Pizza':
            
            from highlight_text import fig_text
            from mplsoccer import PyPizza, FontManager

            font_normal = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto%5Bwdth,wght%5D.ttf')
            font_italic = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto-Italic%5Bwdth,wght%5D.ttf')
            font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                                    'RobotoSlab%5Bwght%5D.ttf')

            #read in the data
            df = pd.read_excel("Data/Shots.xlsx", header = 1 , index_col=None)    

            df = df.drop(['Pos','Squad','Age','Born','FK', 'PK', 'PKatt'],axis=1)
            df.columns = ['Player',"90s", "Goals", "Shots", "Shots on Target", "SoT%", "Shots/90", "SoT/90", "Goals/Shot", "Goals/SoT", "Avg Shot Distance", "Expected Goals", 'Non-Penalty xG', 'npxG/Shot', 'Goals - xG', 'npGoals - npxG']
            df = df.replace(np.nan,0)

            #get parameters
            params = list(df.columns)
            params = params[1:]

            min_range = []
            max_range = []
            for x in params:
                min_range.append(min(df[params][x]))
                
                max_range.append(max(df[params][x]))
                
            max_range[5] = 10.0
            max_range[6] = 5.0
            max_range[9] = 40.0
            max_range[12] = 0.6
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            values = a_values[1:]
            values_2 = b_values[1:]

            # pass True in that parameter-index whose values are to be adjusted
            # here True values are passed for "Pressure Regains", "pAdj Tackles" params
            params_offset = [
                True, True, True, True, True, True, True,
                True, True, True, True, True, True, True, True
            ]

            
            # instantiate PyPizza class
            baker = PyPizza(
                params=params,
                min_range=min_range,        # min range values
                max_range=max_range,        # max range values
                background_color="#000000", straight_line_color="#000000",
                last_circle_color="#000000", last_circle_lw=2.5, other_circle_lw=0,
                other_circle_color="#000000", straight_line_lw=2.5
            )
            
            # plot pizza
            fig, ax = baker.make_pizza(
                values,                     # list of values
                compare_values=values_2,    # passing comparison values
                figsize=(15,15),             # adjust figsize according to your need
                color_blank_space="same",   # use same color to fill blank space
                blank_alpha=0.2,            # alpha for blank-space colors
                param_location=110,         # where the parameters will be added
                kwargs_slices=dict(
                    facecolor="#c80000", edgecolor="#000000",
                    zorder=1, linewidth=2
                ),                          # values to be used when plotting slices
                kwargs_compare=dict(
                    facecolor="#0000c8", edgecolor="#222222", zorder=3, linewidth=2,
                ),                          # values to be used when plotting comparison slices
                kwargs_params=dict(
                    color="#F2F2F2", fontsize=18, zorder=5,
                    fontproperties=font_normal.prop, va="center"
                ),                          # values to be used when adding parameter
                kwargs_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#c80000",
                        boxstyle="round,pad=0.2", lw=2
                    )
                ),                           # values to be used when adding parameter-values
                kwargs_compare_values=dict(
                    color="#000000", fontsize=13,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#0000c8",
                        boxstyle="round,pad=0.2", lw=2
                    )
                )                            # values to be used when adding comparison-values
            )
            
            
            # adjust the texts
            # to adjust text for comparison-values-text pass adj_comp_values=True
            baker.adjust_texts(params_offset, offset=-0.14)

            # add title
            fig_text(
                0.51, 1, f"<{first_player}> vs <{second_player}>",
                size=25, fig=fig,
                highlight_textprops=[{"color": '#c80000'}, {"color": '#0000c8'}],
                ha="center", fontproperties=font_bold.prop, color="#F2F2F2"
            )

            # add credits
            CREDIT_1 = "Data Source: StatsBomb"
            fig.text(
                0.95, 0.005, f"{CREDIT_1}", size=15,
                fontproperties=font_italic.prop, color="#F2F2F2",
                ha="right"
            )

            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)   
            
            
        
        #read in the data
        df = pd.read_excel("Data/Shots.xlsx", header = 1 , index_col=None)    

        df = df.drop(['Pos','Squad','Age','Born','FK', 'PK', 'PKatt'],axis=1)
        df.columns = ['Player',"90s", "Goals", "Shots", "Shots on Target", "SoT%", "Shots/90", "SoT/90", "Goals/Shot", "Goals/SoT", "Avg Shot Distance", "Expected Goals", 'Non-Penalty xG', 'npxG/Shot', 'Goals - xG', 'npGoals - npxG']
        df = df.replace(np.nan,0)
        
        df = df[(df['Player']== first_player) | (df['Player']== second_player)]
        
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_side_bar()
        gb.configure_pagination(enabled = True)
        gridOptions = gb.build()

        AgGrid(df, gridOptions=gridOptions,fit_columns_on_grid_load = True )
        
        
    elif selection == 'Possesion':
                
        with st.expander('Glossary'):
            st.write("90s: Minutes played divided by 90. \n\n Touches: Number of times a player touched the ball. Note: Receiving a pass, then dribbling, then sending a pass counts as one touch. \n\n Attempted Take-Ons: Number of attempts to take on defenders while dribbling. \n\n Tackled: Number of times tackled by a defender during a take-on attempt. \n\n Carries: Number of times the player controlled the ball with their feet. \n\n Progressive Carrying Distance: Total distance, in yards, a player moved the ball while controlling it with their feet towards the opponent's goal. \n\n Total Carrying Distance: Total distance, in yards, a player moved the ball while controlling it with their feet, in any direction \n\n Progressive Carries: Carries that move the ball towards the opponent's goal line at least 10 yards from its furthest point in the last six passes, or any carry into the penalty area. Excludes carries which end in the defending 50% of the pitch. \n\n Miscontrols: Number of times a player failed when attempting to gain control of a ball. \n\n Dispossessed: Number of times a player loses control of the ball after being tackled by an opposing player. Does not include attempted take-ons. \n\n Progressive Passes Received: Completed passes that move the ball towards the opponent's goal line at least 10 yards from its furthest point in the last six passes, or any completed pass into the penalty area. Excludes passes from the defending 40% of the pitch.")
        col1, col2, col3 = st.columns(3)
        def get_first_team():
            
            with col1:
                df = pd.read_excel("Data\Poss.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose First Team:', (choices))
                
                return option
            
        
        def get_second_team():
            
            with col3:
                df = pd.read_excel("Data\Poss.xlsx", header = 1 , index_col=None)
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Squad}')
                choicess = np.array(choices)
                choices = np.unique(choicess)
                option = st.selectbox('Choose Second Team:', (choices))
                
                return option
        
        col4, col5,col6 = st.columns(3)
        
        def get_first_player():
            
            with col4:
                df = pd.read_excel("Data\Poss.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == first_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose First Player:', (choices))
                return option
                 
        def get_second_player():
            
            with col6:
                df = pd.read_excel("Data\Poss.xlsx", header = 1 , index_col=None)
                df = df[df['Squad'] == second_team]
                choices = list()
                for index, row in df.iterrows():
                    choices.append(f'{row.Player}')
                
                option = st.selectbox('Choose Second Player:', (choices))
                return option
        
        
        col7, col8, col9 = st.columns(3)
        
        def get_chart():
            
            with col8:
                option = st.selectbox('Choose Chart Type:',('Radar', 'Pizza'))
                return option
        
        
        first_team = get_first_team()
        second_team = get_second_team() 
        first_player = get_first_player()
        second_player = get_second_player()
        chart_type = get_chart()
        
        if chart_type == 'Radar':
            
            from mplsoccer import Radar, FontManager, grid
                 
            URL1 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-Regular.ttf')
            serif_regular = FontManager(URL1)
            URL2 = ('https://raw.githubusercontent.com/googlefonts/SourceSerifProGFVersion/main/fonts/'
                    'SourceSerifPro-ExtraLight.ttf')
            serif_extra_light = FontManager(URL2)
            URL3 = ('https://raw.githubusercontent.com/google/fonts/main/ofl/rubikmonoone/'
                    'RubikMonoOne-Regular.ttf')
            rubik_regular = FontManager(URL3)
            URL4 = 'https://raw.githubusercontent.com/googlefonts/roboto/main/src/hinted/Roboto-Thin.ttf'
            robotto_thin = FontManager(URL4)
            URL5 = ('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                    'RobotoSlab%5Bwght%5D.ttf')
            robotto_bold = FontManager(URL5)

            #read in the data
            df = pd.read_excel("Data/Poss.xlsx", header = 1 , index_col=None)    

            df = df.drop(['Pos','Squad','Age','Born','Live'],axis=1)
            df.columns = ['Player',"90s", "Total Touches", 'Defensive Penalty Touches','Defensive 3rd Touches','Mid 3rd Touches','Attacking 3rd Touches','Attacking Penalty Touches','Attempted Take-Ons','Succesful Take-ons', 'Succes%', 'Tackled', 'Tackled%','Carries','Total Carrying Distance', 'Progressive Carrying Distance', 'Progressive Carries', 'Carries to Final 3rd','Carries to Penalty Area', 'Miscontrols', 'Dispossessed', 'Passes Received', 'Progressive Passes Received']
            df = df.replace(np.nan,0)
            
            #get parameters
            params = list(df.columns)
            params = params[1:]

            low = []
            high = []
            for x in params:
                low.append(min(df[params][x]))
                
                high.append(max(df[params][x]))
                
            lower_is_better = ["Tackled", "Tackled%", 'Miscontrols', 'Dispossessed']
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            a_values = a_values[1:]
            b_values = b_values[1:]

            radar = Radar(params, low, high,
                          lower_is_better = lower_is_better,
                          # whether to round any of the labels to integers instead of decimal places
                          round_int=[False]*len(params),
                          num_rings=6,  # the number of concentric circles (excluding center circle)
                          # if the ring_width is more than the center_circle_radius then
                          # the center circle radius will be wider than the width of the concentric circles
                          ring_width=1, center_circle_radius=1)

            # creating the figure using the grid function from mplsoccer:
            fig, axs = grid(figheight=14, grid_height=0.915, title_height=0.06, endnote_height=0.025,
                            title_space=0, endnote_space=0, grid_key='radar', axis=False)

            # plot radar
            radar.setup_axis(ax=axs['radar'] ,facecolor='black')  # format axis as a radar
            rings_inner = radar.draw_circles(ax=axs['radar'], facecolor='#28252c', edgecolor='#39353f')
            radar_output = radar.draw_radar_compare(a_values, b_values, ax=axs['radar'],
                                                    kwargs_radar={'facecolor': '#c80000', 'alpha': 0.65},
                                                    kwargs_compare={'facecolor': '#0000c8', 'alpha': 0.45})
            radar_poly, radar_poly2, vertices1, vertices2 = radar_output
            range_labels = radar.draw_range_labels(ax=axs['radar'], fontsize=10, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            param_labels = radar.draw_param_labels(ax=axs['radar'], fontsize=13, color='#fcfcfc',
                                                   fontproperties=robotto_thin.prop)
            axs['radar'].scatter(vertices1[:, 0], vertices1[:, 1],
                                 c='#c80000', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)
            axs['radar'].scatter(vertices2[:, 0], vertices2[:, 1],
                                 c='#0000c8', edgecolors='#6d6c6d', marker='o', s=100, zorder=2)

            # adding the endnote and title text (these axes range from 0-1, i.e. 0, 0 is the bottom left)
            # Note we are slightly offsetting the text from the edges by 0.01 (1%, e.g. 0.99)
            endnote_text = axs['endnote'].text(0.99, 0.5, 'Data Source: StatsBomb', fontsize=15, color = '#fcfcfc',
                                               fontproperties=robotto_thin.prop, ha='right', va='center')
            title1_text = axs['title'].text(0.01, 0.65, first_player, fontsize=25, color='#c80000',
                                            fontproperties=robotto_bold.prop, ha='left', va='center')
            title2_text = axs['title'].text(0.01, 0.25, first_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='left', va='center', color='#c80000')
            title3_text = axs['title'].text(0.99, 0.65, second_player, fontsize=25,
                                            fontproperties=robotto_bold.prop,
                                            ha='right', va='center', color='#0000c8')
            title4_text = axs['title'].text(0.99, 0.25, second_team, fontsize=20,
                                            fontproperties=robotto_thin.prop,
                                            ha='right', va='center', color='#0000c8')
            fig.set_facecolor('#000000')
            
            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)
            
            
        elif chart_type == 'Pizza':
            
            from highlight_text import fig_text
            from mplsoccer import PyPizza, FontManager

            font_normal = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto%5Bwdth,wght%5D.ttf')
            font_italic = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/roboto/'
                                      'Roboto-Italic%5Bwdth,wght%5D.ttf')
            font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                                    'RobotoSlab%5Bwght%5D.ttf')

            #read in the data
            df = pd.read_excel("Data/Poss.xlsx", header = 1 , index_col=None)    

            df = df.drop(['Pos','Squad','Age','Born','Live'],axis=1)
            df.columns = ['Player',"90s", "Total Touches", 'Defensive Penalty Touches','Defensive 3rd Touches','Mid 3rd Touches','Attacking 3rd Touches','Attacking Penalty Touches','Attempted Take-Ons','Succesful Take-ons', 'Succes%', 'Tackled', 'Tackled%','Carries','Total Carrying Distance', 'Progressive Carrying Distance', 'Progressive Carries', 'Carries to Final 3rd','Carries to Penalty Area', 'Miscontrols', 'Dispossessed', 'Passes Received', 'Progressive Passes Received']
            df = df.replace(np.nan,0)

            #get parameters
            params = list(df.columns)
            params = params[1:]

            min_range = []
            max_range = []
            for x in params:
                min_range.append(min(df[params][x]))
                
                max_range.append(max(df[params][x]))
                
            df = df[(df['Player']== first_player) | (df['Player']== second_player)].reset_index()
            df = df.drop(['index'], axis=1)

            params = list(df.columns)
            params = params[1:]

            a_values = []
            b_values = []


                
            for x in range(len(df['Player'])):
                if df['Player'][x] == first_player:
                    a_values = df.iloc[x].values.tolist()
                if df['Player'][x] == second_player:
                    b_values = df.iloc[x].values.tolist()
                    
            values = a_values[1:]
            values_2 = b_values[1:]

            # pass True in that parameter-index whose values are to be adjusted
            # here True values are passed for "Pressure Regains", "pAdj Tackles" params
            params_offset = [
                True, True, True, True, True, True,
                True, True, True, True, True, True,
                True, True, True, True, True, True,
                True, True, True, True
            ]

            
            # instantiate PyPizza class
            baker = PyPizza(
                params=params,
                min_range=min_range,        # min range values
                max_range=max_range,        # max range values
                background_color="#000000", straight_line_color="#000000",
                last_circle_color="#000000", last_circle_lw=2.5, other_circle_lw=0,
                other_circle_color="#000000", straight_line_lw=2.5
            )
            
            # plot pizza
            fig, ax = baker.make_pizza(
                values,                     # list of values
                compare_values=values_2,    # passing comparison values
                figsize=(15,15),             # adjust figsize according to your need
                color_blank_space="same",   # use same color to fill blank space
                blank_alpha=0.2,            # alpha for blank-space colors
                param_location=110,         # where the parameters will be added
                kwargs_slices=dict(
                    facecolor="#c80000", edgecolor="#000000",
                    zorder=1, linewidth=2
                ),                          # values to be used when plotting slices
                kwargs_compare=dict(
                    facecolor="#0000c8", edgecolor="#222222", zorder=3, linewidth=2,
                ),                          # values to be used when plotting comparison slices
                kwargs_params=dict(
                    color="#F2F2F2", fontsize=10, zorder=5,
                    fontproperties=font_normal.prop, va="center"
                ),                          # values to be used when adding parameter
                kwargs_values=dict(
                    color="#000000", fontsize=7,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#c80000",
                        boxstyle="round,pad=0.2", lw=2
                    )
                ),                           # values to be used when adding parameter-values
                kwargs_compare_values=dict(
                    color="#000000", fontsize=7,
                    fontproperties=font_normal.prop, zorder=3,
                    bbox=dict(
                        edgecolor="#000000", facecolor="#0000c8",
                        boxstyle="round,pad=0.2", lw=2
                    )
                )                            # values to be used when adding comparison-values
            )
            
            
            # adjust the texts
            # to adjust text for comparison-values-text pass adj_comp_values=True
            baker.adjust_texts(params_offset, offset=-0.08)

            # add title
            fig_text(
                0.51, 1, f"<{first_player}> vs <{second_player}>",
                size=25, fig=fig,
                highlight_textprops=[{"color": '#c80000'}, {"color": '#0000c8'}],
                ha="center", fontproperties=font_bold.prop, color="#F2F2F2"
            )

            # add credits
            CREDIT_1 = "Data Source: StatsBomb"
            fig.text(
                0.95, 0.005, f"{CREDIT_1}", size=15,
                fontproperties=font_italic.prop, color="#F2F2F2",
                ha="right"
            )

            st.write("#")
            col10, col11, col12 = st.columns(3)
            col11.pyplot(fig)   
            
            
        
        #read in the data
        df = pd.read_excel("Data/Poss.xlsx", header = 1 , index_col=None)    

        df = df.drop(['Pos','Squad','Age','Born','Live'],axis=1)
        df.columns = ['Player',"90s", "Total Touches", 'Defensive Penalty Touches','Defensive 3rd Touches','Mid 3rd Touches','Attacking 3rd Touches','Attacking Penalty Touches','Attempted Take-Ons','Succesful Take-ons', 'Succes%', 'Tackled', 'Tackled%','Carries','Total Carrying Distance', 'Progressive Carrying Distance', 'Progressive Carries', 'Carries to Final 3rd','Carries to Penalty Area', 'Miscontrols', 'Dispossessed', 'Passes Received', 'Progressive Passes Received']
        df = df.replace(np.nan,0)
        
        df = df[(df['Player']== first_player) | (df['Player']== second_player)]
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_side_bar()
        gb.configure_pagination(enabled = True)
        gridOptions = gb.build()

        AgGrid(df, gridOptions=gridOptions,fit_columns_on_grid_load = False )