#frame and router, layout and putting together all the pages

import dash
from dash import dcc, Dash, html, callback, Input, Output
from utils.data_loader import load_channel_stats, list_channels, data_as_of

#need suppress_callback_exceptions for dynamic and multipage because dash tries to check if all the elements are there at the start
app = Dash(__name__, use_pages = True, suppress_callback_exceptions = True) #when using  __name__ dash will scan assets folder automatically for the css file
server = app.server #standard if ever want to deploy

#channels in the db for the dropdown, read once at startup so newly fetched channels need a restart
channel_options = list_channels()

# to prepare for channel count, format number since people have billions of views, subs etc
def format_count(n):
    if n is None:
        return "Hidden"
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}BIL"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    return f"{n:,}"

app.layout = html.Div([
    html.Div([
        html.Div([ #icon + title side by side, both filled by update_channel_header
            html.Img(id = "channel_icon", className = "channel_icon", alt = "Channel icon"),
            html.Div([
                html.H2(id = "channel_title"),
                html.P(id = "data_as_of", className = "data_as_of"), #when fetch_all last saved this channel
            ]),
        ], className = "channel_brand"),
        dcc.Dropdown(id = "channel", options = channel_options, value = "@ludwig",
                     clearable = False, style = {"width": "220px"}),
        html.Div([ #wrapper into python list
            dcc.Link(page['name'], href = page['path'], className = "nav-link") #will show a link which you can click on to change page, list comprehension
            for page in dash.page_registry.values() #get page for every page registered so no need to hard the names like best page, best thumbnails etc
        ], className = "nav-links")
    ], className = "navbar"),

    #div for the channel stats, values filled by update_channel_header
    html.Div([
        #div for each stat, subscriber, views, uploads
        html.Div([
           html.P(id = "stat_subs", className = "stat_value") ,
           html.P("Subscribers", className = "stat_label")
        ], className = "stat_card"),
        html.Div([
            html.P(id = "stat_views", className = "stat_value"),
            html.P("Total Views", className= "stat_label")
        ], className = "stat_card"),
        html.Div([
            html.P(id = "stat_uploads", className = "stat_value"),
            html.P("Videos Uploaded", className = "stat_label")
        ], className = "stat_card")

    ], className= "stat_bar"),
    dash.page_container
])

#runs on page load with the dropdown's starting value, then whenever a channel is picked
@callback(
    Output("channel_icon", "src"),
    Output("channel_title", "children"),
    Output("stat_subs", "children"),
    Output("stat_views", "children"),
    Output("stat_uploads", "children"),
    Output("data_as_of", "children"),
    Input("channel", "value"),
)
def update_channel_header(handle):
    stats = load_channel_stats(handle)
    return (
        stats['channel_icon'],
        f"Channel Dashboard for {stats['channel_title']}",
        format_count(stats['subscriber_count']),
        format_count(stats['total_view_count']),
        format_count(stats['video_count']),
        f"Data as of {data_as_of(handle):%d %b %Y, %H:%M} UTC",
    )

if __name__ == "__main__":
    app.run(debug=True)
