#frame and router, layout and putting together all the pages

import dash
from dash import dcc, Dash, html, callback, clientside_callback, Input, Output, State, ALL, ctx, no_update
from utils.data_loader import load_channel_stats, list_channels, data_as_of

#need suppress_callback_exceptions for dynamic and multipage because dash tries to check if all the elements are there at the start
app = Dash(__name__, use_pages = True, suppress_callback_exceptions = True) #when using  __name__ dash will scan assets folder automatically for the css file
server = app.server #standard if ever want to deploy

#channels in the db for the dropdown, read once at startup so newly fetched channels need a restart
channel_options = list_channels()
title_of = {o["value"]: o["label"] for o in channel_options}

def match_channels(text):
    """channels whose name or handle contains text, names starting with it first"""
    q = (text or "").strip().lower()
    hits = [o for o in channel_options if q in o["label"].lower() or q in o["value"].lower()]
    return sorted(hits, key = lambda o: not o["label"].lower().startswith(q)) #sorted keeps a-z order within each group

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
        #type to filter, Enter picks the closest match, or click one from the list
        #the picked channel's name sits in the placeholder so clicking the box shows the full list
        html.Div([
            dcc.Input(id = "channel_box", value = "", placeholder = title_of["@ludwig"],
                      autoComplete = "off", className = "channel_box"),
            html.Div(id = "channel_menu", className = "channel_menu"), #shown by css while the box has focus
        ], className = "channel_picker"),
        dcc.Store(id = "channel", data = "@ludwig"), #the picked handle, every page reads this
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

#refill the list on every keystroke
@callback(Output("channel_menu", "children"), Input("channel_box", "value"))
def update_channel_menu(text):
    hits = match_channels(text)
    if not hits:
        return html.Div("No matching channel", className = "channel_empty")
    return [html.Button(o["label"], id = {"type": "channel_option", "handle": o["value"]},
                        n_clicks = 0, className = "channel_option") for o in hits]

#a click on a list item, or Enter in the box (picks the closest match)
@callback(
    Output("channel", "data"),
    Output("channel_box", "value"),
    Output("channel_box", "placeholder"),
    Input({"type": "channel_option", "handle": ALL}, "n_clicks"),
    Input("channel_box", "n_submit"),
    State("channel_box", "value"),
    prevent_initial_call = True,
)
def pick_channel(_clicks, _submits, text):
    if ctx.triggered_id == "channel_box":
        hits = match_channels(text)
        if not hits:
            return no_update, no_update, no_update
        handle = hits[0]["value"]
    else:
        if not ctx.triggered[0]["value"]: #new list items fire with n_clicks 0, not a real click
            return no_update, no_update, no_update
        handle = ctx.triggered_id["handle"]
    return handle, "", title_of[handle]

#after a pick, take focus off the box so the list closes
clientside_callback(
    "function(h) { document.activeElement && document.activeElement.blur(); return window.dash_clientside.no_update; }",
    Output("channel_menu", "title"), #dummy output, nothing is written
    Input("channel", "data"),
    prevent_initial_call = True,
)

#runs on page load with the starting channel, then whenever a channel is picked
@callback(
    Output("channel_icon", "src"),
    Output("channel_title", "children"),
    Output("stat_subs", "children"),
    Output("stat_views", "children"),
    Output("stat_uploads", "children"),
    Output("data_as_of", "children"),
    Input("channel", "data"),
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
