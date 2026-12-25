"""Transforms Telegram's built-in night.tdesktop-theme into EasyGram's Graphite + Orange default theme."""
import re
import zipfile
import io
import os

OVERRIDES = {
    # Surfaces: graphite-grey with black undertones (not pure #000000)
    'windowBg': '#16181c',
    'windowBgOver': '#1f2228',
    'windowBgRipple': '#282c34',
    'windowBgActive': '#ff7a00',
    'windowFg': '#f0f1f3',
    'windowFgOver': '#ffffff',
    'windowFgActive': '#ffffff',
    'windowSubTextFg': '#9a9ea6',
    'windowSubTextFgOver': '#c5c9d1',
    'windowBoldFg': '#f5f6f8',
    'windowBoldFgOver': '#ffffff',
    'windowActiveTextFg': '#ff9a33',
    'windowShadowFg': '#000000',
    'windowShadowFgFallback': '#0a0b0d',

    # Inputs & buttons
    'filterInputBg': '#22252b',
    'filterInputActiveBg': '#262a31',
    'filterInputInactiveBg': '#22252b',
    'activeButtonBg': '#ff7a00',
    'activeButtonBgOver': '#ff8c1a',
    'activeButtonBgRipple': '#e06400',
    'activeButtonFg': '#ffffff',
    'activeButtonFgOver': '#ffffff',
    'activeButtonSecondaryFg': '#ffd8b0',
    'lightButtonFg': '#ff9a33',
    'lightButtonFgOver': '#ffb05c',

    # Left folders rail
    'sideBarBg': '#101114',
    'sideBarBgActive': '#1d1915',
    'sideBarBgRipple': '#26211c',
    'sideBarTextFg': '#8b909a',
    'sideBarTextFgActive': '#ff9a33',
    'sideBarIconFg': '#8b909a',
    'sideBarIconFgActive': '#ff9a33',
    'sideBarBadgeBg': '#ff7a00',
    'sideBarBadgeBgMuted': '#343840',
    'sideBarBadgeFg': '#ffffff',

    # Dialog list
    'dialogsBg': '#16181c',
    'dialogsBgOver': '#1f2228',
    'dialogsBgActive': '#2a241f',
    'dialogsRippleBg': '#282c34',
    'dialogsRippleBgActive': '#3a2d22',
    'dialogsNameFg': '#f0f1f3',
    'dialogsNameFgOver': '#ffffff',
    'dialogsNameFgActive': '#ffffff',
    'dialogsTextFg': '#9a9ea6',
    'dialogsTextFgOver': '#b4b8c0',
    'dialogsTextFgActive': '#ffd8b0',
    'dialogsTextFgService': '#ff9a33',
    'dialogsTextFgServiceOver': '#ffb05c',
    'dialogsTextFgServiceActive': '#ffbe7a',
    'dialogsDateFg': '#6e737c',
    'dialogsDateFgOver': '#8b909a',
    'dialogsDateFgActive': '#ffbe7a',
    'dialogsUnreadBg': '#ff7a00',
    'dialogsUnreadBgOver': '#ff8c1a',
    'dialogsUnreadBgActive': '#ffffff',
    'dialogsUnreadBgMuted': '#343840',
    'dialogsUnreadBgMutedOver': '#424752',
    'dialogsUnreadBgMutedActive': '#ffd8b0',
    'dialogsUnreadFg': '#ffffff',
    'dialogsUnreadFgActive': '#16181c',
    'dialogsSentIconFg': '#ff9a33',
    'dialogsSentIconFgOver': '#ffb05c',
    'dialogsSentIconFgActive': '#ffbe7a',

    # Chat area & bubbles
    'titleBg': '#16181c',
    'titleBgActive': '#16181c',
    'titleShadow': '#00000000',
    'historyComposeAreaBg': '#16181c',
    'historyComposeIconFg': '#8b909a',
    'historyComposeIconFgOver': '#ff9a33',
    'historySendIconFg': '#ff7a00',
    'historySendIconFgOver': '#ff9a33',
    'historyToDownBg': '#1e2127',
    'historyToDownBgOver': '#282c34',
    'historyToDownFg': '#d0d4dc',
    'historyToDownFgOver': '#ff9a33',
    'msgInBg': '#1b1d22',
    'msgInBgSelected': '#2f2822',
    'msgOutBg': '#332316',
    'msgOutBgSelected': '#4a311d',
    'msgInServiceFg': '#ff9a33',
    'msgOutServiceFg': '#ffb05c',
    'msgInReplyBarColor': '#ff7a00',
    'msgOutReplyBarColor': '#ff9a33',
    'msgInDateFg': '#7a7f8a',
    'msgOutDateFg': '#cfa47b',
    'historyLinkInFg': '#ff9a33',
    'historyLinkOutFg': '#ffb870',
    'historyOutIconFg': '#ff9a33',
    'historyOutIconFgSelected': '#ffbe7a',
    'msgServiceBg': '#1b1d22cc',
    'msgServiceFg': '#e6e8ec',
    'menuBg': '#1a1c21',
    'menuBgOver': '#252830',
    'menuIconFg': '#9a9ea6',
    'menuIconFgOver': '#ff9a33',
    'shadowFg': '#00000066',
    'topBarBg': '#16181c',
}

def apply(theme_path):
    """Rewrite colors.tdesktop-theme inside night.tdesktop-theme zip."""
    if not os.path.exists(theme_path):
        raise FileNotFoundError(theme_path)
    with zipfile.ZipFile(theme_path, 'r') as zin:
        items = {}
        for info in zin.infolist():
            items[info.filename] = zin.read(info.filename)

    if 'colors.tdesktop-theme' not in items:
        raise RuntimeError('colors.tdesktop-theme not found inside ' + theme_path)

    text = items['colors.tdesktop-theme'].decode('utf-8')
    applied = 0
    for key, val in OVERRIDES.items():
        pattern = re.compile(rf'^({re.escape(key)}\s*:\s*)([^;\r\n]+)(;.*)$', re.MULTILINE)
        if pattern.search(text):
            text = pattern.sub(rf'\g<1>{val}\g<3>', text)
            applied += 1
        else:
            text += f'\n{key}: {val};'
            applied += 1

    items['colors.tdesktop-theme'] = text.encode('utf-8')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in items.items():
            zout.writestr(name, data)
    with open(theme_path, 'wb') as f:
        f.write(buf.getvalue())
    print(f'EasyGram graphite+orange theme written ({applied} colors updated) -> {theme_path}')
