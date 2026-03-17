"""
BracketIQ March Madness — 68 tournament teams config.
Maps display names → KenPom names and provides team colors.
"""

TOURNAMENT_TEAMS = {
    # 1-seeds
    "Duke Blue Devils": "Duke",
    "Arizona Wildcats": "Arizona",
    "Michigan Wolverines": "Michigan",
    "Florida Gators": "Florida",
    # 2-seeds
    "UConn Huskies": "Connecticut",
    "Purdue Boilermakers": "Purdue",
    "Iowa State Cyclones": "Iowa St.",
    "Houston Cougars": "Houston",
    # 3-seeds
    "Michigan State Spartans": "Michigan St.",
    "Gonzaga Bulldogs": "Gonzaga",
    "Virginia Cavaliers": "Virginia",
    "Illinois Fighting Illini": "Illinois",
    # 4-seeds
    "Kansas Jayhawks": "Kansas",
    "Arkansas Razorbacks": "Arkansas",
    "Alabama Crimson Tide": "Alabama",
    "Nebraska Cornhuskers": "Nebraska",
    # 5-seeds
    "St. John's Red Storm": "St. John's",
    "Wisconsin Badgers": "Wisconsin",
    "Texas Tech Red Raiders": "Texas Tech",
    "Vanderbilt Commodores": "Vanderbilt",
    # 6-seeds
    "Louisville Cardinals": "Louisville",
    "BYU Cougars": "BYU",
    "Tennessee Volunteers": "Tennessee",
    "North Carolina Tar Heels": "North Carolina",
    # 7-seeds
    "UCLA Bruins": "UCLA",
    "Miami Hurricanes": "Miami FL",
    "Kentucky Wildcats": "Kentucky",
    "Saint Mary's Gaels": "Saint Mary's",
    # 8-seeds
    "Ohio State Buckeyes": "Ohio St.",
    "Villanova Wildcats": "Villanova",
    "Georgia Bulldogs": "Georgia",
    "Clemson Tigers": "Clemson",
    # 9-seeds
    "TCU Horned Frogs": "TCU",
    "Utah State Aggies": "Utah St.",
    "Saint Louis Billikens": "Saint Louis",
    "Iowa Hawkeyes": "Iowa",
    # 10-seeds
    "UCF Knights": "UCF",
    "Missouri Tigers": "Missouri",
    "Santa Clara Broncos": "Santa Clara",
    "Texas A&M Aggies": "Texas A&M",
    # 11-seeds
    "South Florida Bulls": "South Florida",
    "Texas Longhorns": "Texas",
    "NC State Wolfpack": "N.C. State",
    "Miami (Ohio) RedHawks": "Miami OH",
    "SMU Mustangs": "SMU",
    "VCU Rams": "VCU",
    # 12-seeds
    "Northern Iowa Panthers": "Northern Iowa",
    "High Point Panthers": "High Point",
    "Akron Zips": "Akron",
    "McNeese Cowboys": "McNeese St.",
    # 13-seeds
    "Cal Baptist Lancers": "Cal Baptist",
    "Hawai'i Rainbow Warriors": "Hawaii",
    "Hofstra Pride": "Hofstra",
    "Troy Trojans": "Troy",
    # 14-seeds
    "North Dakota State Bison": "North Dakota St.",
    "Kennesaw State Owls": "Kennesaw St.",
    "Wright State Raiders": "Wright St.",
    "Penn Quakers": "Penn",
    # 15-seeds
    "Furman Paladins": "Furman",
    "Queens University Royals": "Queens",
    "Tennessee State Tigers": "Tennessee St.",
    "Idaho Vandals": "Idaho",
    # 16-seeds
    "Siena Saints": "Siena",
    "LIU Sharks": "LIU",
    "UMBC Retrievers": "UMBC",
    "Howard Bison": "Howard",
    "Prairie View A&M Panthers": "Prairie View A&M",
}

TEAM_COLORS = {
    "Duke": ("#003087", "#FFFFFF"),
    "Arizona": ("#CC0033", "#003366"),
    "Michigan": ("#FFCB05", "#00274C"),
    "Florida": ("#0021A5", "#FA4616"),
    "Connecticut": ("#000E2F", "#FFFFFF"),
    "Purdue": ("#CEB888", "#000000"),
    "Iowa St.": ("#C8102E", "#F1BE48"),
    "Houston": ("#C8102E", "#FFFFFF"),
    "Michigan St.": ("#18453B", "#FFFFFF"),
    "Gonzaga": ("#002967", "#C4161C"),
    "Virginia": ("#232D4B", "#F84C1E"),
    "Illinois": ("#E84A27", "#13294B"),
    "Kansas": ("#0051BA", "#E8000D"),
    "Arkansas": ("#9D2235", "#FFFFFF"),
    "Alabama": ("#9E1B32", "#FFFFFF"),
    "Nebraska": ("#E41C38", "#FFFFFF"),
    "St. John's": ("#CC0000", "#FFFFFF"),
    "Wisconsin": ("#C5050C", "#FFFFFF"),
    "Texas Tech": ("#CC0000", "#000000"),
    "Vanderbilt": ("#866D4B", "#000000"),
    "Louisville": ("#AD0000", "#000000"),
    "BYU": ("#002E5D", "#FFFFFF"),
    "Tennessee": ("#FF8200", "#FFFFFF"),
    "North Carolina": ("#7BAFD4", "#FFFFFF"),
    "UCLA": ("#2D68C4", "#F2A900"),
    "Miami FL": ("#F47321", "#005030"),
    "Kentucky": ("#0033A0", "#FFFFFF"),
    "Saint Mary's": ("#D50032", "#00386B"),
    "Ohio St.": ("#BB0000", "#666666"),
    "Villanova": ("#003366", "#FFFFFF"),
    "Georgia": ("#BA0C2F", "#000000"),
    "Clemson": ("#F56600", "#522D80"),
    "TCU": ("#4D1979", "#A3A9AC"),
    "Utah St.": ("#0F2439", "#FFFFFF"),
    "Saint Louis": ("#003DA5", "#FFFFFF"),
    "Iowa": ("#FFCD00", "#000000"),
    "UCF": ("#000000", "#BA9B37"),
    "Missouri": ("#F1B82D", "#000000"),
    "Santa Clara": ("#862633", "#FFFFFF"),
    "Texas A&M": ("#500000", "#FFFFFF"),
    "South Florida": ("#006747", "#CFC493"),
    "Texas": ("#BF5700", "#FFFFFF"),
    "N.C. State": ("#CC0000", "#FFFFFF"),
    "Miami OH": ("#C3142D", "#FFFFFF"),
    "SMU": ("#CC0035", "#0033A0"),
    "VCU": ("#000000", "#F8B800"),
    "Northern Iowa": ("#4B116F", "#FFCC00"),
    "High Point": ("#330072", "#FFFFFF"),
    "Akron": ("#041E42", "#A89968"),
    "McNeese St.": ("#00529B", "#FFC72C"),
    "Cal Baptist": ("#002554", "#BF9539"),
    "Hawaii": ("#024731", "#FFFFFF"),
    "Hofstra": ("#00529B", "#FFCC00"),
    "Troy": ("#8B2332", "#000000"),
    "North Dakota St.": ("#006A31", "#FFC72C"),
    "Kennesaw St.": ("#FDBB30", "#000000"),
    "Wright St.": ("#007A33", "#D7A641"),
    "Penn": ("#011F5B", "#990000"),
    "Furman": ("#582C83", "#FFFFFF"),
    "Queens": ("#002D6C", "#A89968"),
    "Tennessee St.": ("#00539F", "#FFFFFF"),
    "Idaho": ("#B5985A", "#000000"),
    "Siena": ("#006747", "#FFCC00"),
    "LIU": ("#003087", "#FFFFFF"),
    "UMBC": ("#000000", "#FFBB00"),
    "Howard": ("#003A63", "#E51937"),
    "Prairie View A&M": ("#4F2D7F", "#FDAA30"),
}


def get_team_color(kenpom_name: str, side: str = "a") -> str:
    """Return primary color for a team, falling back to blue/red by side."""
    if kenpom_name in TEAM_COLORS:
        return TEAM_COLORS[kenpom_name][0]
    return "#3498db" if side == "a" else "#e74c3c"
