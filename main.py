import streamlit as st
import pandas as pd
import smartsheet

APP_NAME = 'Assignment Auditor'


@st.cache_data(ttl=300)
def smartsheet_to_dataframe(sheet_id):
    smartsheet_client = smartsheet.Smartsheet(st.secrets['smartsheet']['access_token'])
    sheet             = smartsheet_client.Sheets.get_sheet(sheet_id)
    columns           = [col.title for col in sheet.columns]
    rows              = []
    for row in sheet.rows: rows.append([cell.value for cell in row.cells])
    return pd.DataFrame(rows, columns=columns)


st.set_page_config(page_title=APP_NAME, page_icon='📝', layout='wide')

st.image(st.secrets['images']["rr_logo"], width=100)

st.title(APP_NAME)
st.info('An audit of liaison assignments within: Escapia, Breezeway, or Smartsheets.')

df = smartsheet_to_dataframe(st.secrets['smartsheet']['sheets']['liaisons'])

df = df[['Unit_Code','HL','OL','OL Secondary/Transition']]
df.columns = ['Unit_Code', 'HL', 'OL', 'OL2']
df['OL2'] = df['OL2'].str.replace(r'\s*\(.*\)', '', regex=True)

for col in ['HL', 'OL', 'OL2']: df[f'{col}_First'] = df[col].str.split().str[0]

df['Assignments'] = df.drop(['Unit_Code'], axis=1).apply(lambda row: [x for x in row if pd.notnull(x)], axis=1)

df = df[['Unit_Code', 'Assignments']]

df = df.dropna(subset=['Assignments'])

tabs = st.tabs(['🗓️ Escapia','💨 Breezeway','📋 Smartsheets'])

with tabs[0]:

    file = st.file_uploader('**Amenity String Report** | Units / Reports / Amenity String Report', type=['CSV'])

    if file:

        adf = pd.read_csv(file)
        adf = adf[['Unit_Code','Amenity_Notes']]
        adf['Assignments'] = adf['Amenity_Notes'].str.split(r'\s*[/\-]\s*').apply(lambda x: [item.strip() for item in x] if isinstance(x, list) else [])
        adf = adf[['Unit_Code', 'Assignments']]

        temp_df = df.copy()
        temp_df['Assignments'] = temp_df['Assignments'].apply(lambda x: [item for item in x if ' ' not in item])

        ea_df = pd.merge(temp_df, adf, on='Unit_Code', suffixes=('_Liaisons', '_Escapia'))
        ea_df['Match'] = ea_df.apply(
            lambda row: set(row['Assignments_Liaisons']) == set(row['Assignments_Escapia']),
            axis=1
            )

        ea_df = ea_df[ea_df['Match'] == False]
        ea_df = ea_df.drop(['Match'], axis=1)


        ea_df['Remove'] = ea_df.apply(
            lambda row: list(set(row['Assignments_Escapia']) - set(row['Assignments_Liaisons'])),
            axis=1
            )
        
        ea_df['Add'] = ea_df.apply(
            lambda row: list(set(row['Assignments_Liaisons']) - set(row['Assignments_Escapia'])),
            axis=1
            )

        st.subheader('Audit')
        st.dataframe(ea_df, hide_index=True)

    with tabs[1]:

        st.info('Breezeway audit coming soon!')

    with tabs[2]:

        st.info('Smartsheets audit coming soon!')