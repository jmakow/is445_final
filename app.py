import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import altair as alt
st.title("Exhaustion Leading to Injury")
st.caption("By John Makowiecki")

sheets = pd.read_excel("fra_work_histories.xlsx", sheet_name=None,
                       header=1, dtype={"SubjectID": str})
df = pd.concat(sheets, names=["Quarter"]).reset_index(level=0)



df = df[df["Accident type"].isin(["HF", "NHF"])]
df["OnDutyTime"] = pd.to_datetime(df["OnDutyTime"])
df["start_hour"] = df["OnDutyTime"].dt.hour

hf = df[df["Accident type"] == "HF"]
nhf = df[df["Accident type"] == "NHF"]

st.write("Trains run across the United States around the clock, and someone has to be at the controls. "
         " That means railroad crews often work early, late, or "
         "constantly changing shifts. This project asks do those schedules make "
         "mistakes more likely?")

st.image("Rail_Map.png", caption="U.S. rail lines (gray) and urban areas (orange), with Illinois in blue. "
         "Chicago is the country's biggest rail hub. Map I made from U.S. Census Bureau TIGER/Line 2026 data.")

st.write("To find out, I used a Federal Railroad Administration dataset with the work schedules of train "
         "crews in the month before they were in an accident. Each accident is labeled one of two ways: "
         "human-factor accidents were caused by a crew mistake, like missing a signal, and other-cause "
         "accidents were caused by things like broken track or equipment. The second group is a fair "
         "comparison, because a work schedule can't break a rail. If schedules didn't matter, both groups "
         "should have started their shifts at about the same times.")

fig, ax = plt.subplots()
ax.hist(hf["start_hour"], label="HF", alpha=0.5, bins=24, density=True)
ax.hist(nhf["start_hour"], label="NHF", alpha=0.5 , bins=24, density=True)
ax.set_xlabel("Hour shift started")
ax.set_ylabel("Share of shifts")
ax.legend()
st.pyplot(fig)

st.write("Both groups mostly start work in the morning, but crews in human-factor accidents show a "
         "bigger spike around 6 to 7 a.m. The chart below makes that easier to see. Each bar shows what "
         "percent of shifts starting at that hour belonged to crews in human factor accidents. "
         "Drag across any hours and the red line shows the average for the hours you picked.")

df["HF_percent"] = (df["Accident type"] == "HF") * 100 
chart_df = df[["start_hour", "HF_percent"]]             


alt.data_transformers.disable_max_rows()
brush = alt.selection_interval(encodings=['x'])

bars = alt.Chart().mark_bar().encode(
    x='start_hour:O',
    y='mean(HF_percent):Q',
    opacity=alt.when(brush).then(alt.value(1)).otherwise(alt.value(0.7)),
).add_params(brush)

line = alt.Chart().mark_rule(color='firebrick').encode(
    y='mean(HF_percent):Q',
    size=alt.SizeValue(3)
).transform_filter(
    brush
)

main_chart = alt.layer(bars, line, data=chart_df).properties(
    title='Share of Shifts Worked by Crews in Human-Factor Accidents, by Start Hour'
)
st.altair_chart(main_chart)

st.write("Overall, about 27% of shifts belong to crews in human-factor accidents. Shifts starting at "
         "6 a.m. are the highest, at about 33%, while 8 a.m. is one of the lowest. Very early starts cut "
         "into the end of the night, when sleep is deepest, so this pattern fits the idea that tired "
         "crews make more mistakes. It doesn't prove a schedule caused any single accident, but it "
         "suggests that when we ask people to work matters for train safety.")

st.subheader("Sources")
st.write("- Main dataset: Federal Railroad Administration, Work Schedules and Sleep Patterns of Railroad "
         "Employees: Fatigue Accident Validation Database. https://data.transportation.gov/d/sqd9-uqzd\n"
         "- Rail map data: U.S. Census Bureau TIGER/Line 2026 (rails, urban areas, states). "
         "https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html")
