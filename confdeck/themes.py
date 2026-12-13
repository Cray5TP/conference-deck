"""Colour themes. All colours are hex strings without '#'."""
THEMES = {
    "navy": dict(primary="1F3864", accent="ED7D31", text="262626", muted="595959",
                 light="EEF1F7", tab_idle="B4C2DA"),
    "mono": dict(primary="262626", accent="7F7F7F", text="262626", muted="595959",
                 light="EFEFEF", tab_idle="BFBFBF"),
    "forest": dict(primary="1E5631", accent="D98E04", text="262626", muted="595959",
                   light="EDF4EE", tab_idle="B5D0BB"),
}
FONT = "Arial"      # Latin
FONT_EA = "Pretendard"  # East Asian fallback; PowerPoint substitutes if missing
