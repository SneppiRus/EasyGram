"""Turns a clean Telegram Desktop checkout into EasyGram. Run: python apply.py <tdesktop folder>"""
import os, shutil, sys

import logo
import theme

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(sys.argv[1], 'Telegram')
src = os.path.join(root, 'SourceFiles')

def edit(path, *pairs):
    with open(path, encoding='utf-8', newline='') as f:
        text = f.read()
    crlf = '\r\n' in text
    text = text.replace('\r\n', '\n')
    for old, new in pairs:
        if text.count(old) < 1:
            sys.exit(f'Not found in {path}: {old[:70]!r}')
        text = text.replace(old, new, 1)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text.replace('\n', '\r\n') if crlf else text)

S = lambda name: os.path.join(src, *name.split('/'))

# Copy EasyGram core helper files.
for name in ('easy.cpp', 'easy.h'):
    shutil.copy(os.path.join(here, name), S('ui/effects/' + name))
edit(os.path.join(root, 'CMakeLists.txt'),
    ('    ui/effects/thanos_effect.cpp\n',
     '    ui/effects/easy.cpp\n    ui/effects/easy.h\n    ui/effects/thanos_effect.cpp\n'))

# Branding (keep standard Telegram theme untouched).
edit(S('core/version.h'),
    ('{53F49750-6209-4FBF-9CA8-7A333C87D1ED}', '{7E2A9B14-6C5D-4F31-9E08-2B7C4D1E5A92}'),
    ('AppName = "Telegram Desktop"_cs', 'AppName = "EasyGram"_cs'),
    ('AppFile = "Telegram"_cs', 'AppFile = "EasyGram"_cs'))
edit(S('boxes/about_box.cpp'),
    ('auto result = QString::fromLatin1(AppVersionStr);', 'auto result = u"0.3"_q;'))
edit(os.path.join(root, 'Resources', 'winrc', 'Telegram.rc'),
    ('FILEVERSION 7,5,4,0', 'FILEVERSION 0,3,0,0'),
    ('PRODUCTVERSION 7,5,4,0', 'PRODUCTVERSION 0,3,0,0'),
    ('"CompanyName", "Telegram FZ-LLC"', '"CompanyName", "SneppiRus"'),
    ('"FileDescription", "Telegram Desktop"', '"FileDescription", "EasyGram"'),
    ('"FileVersion", "7.5.4.0"', '"FileVersion", "0.3"'),
    ('"ProductName", "Telegram Desktop"', '"ProductName", "EasyGram"'),
    ('"ProductVersion", "7.5.4.0"', '"ProductVersion", "0.3"'))
# Default to night mode so EasyGram's Graphite + Orange theme is active on fresh start.
edit(S('window/themes/window_theme.h'),
    ('\tbool _nightMode = false;\n',
     '\tbool _nightMode = true;\n'))
edit(S('window/main_window.cpp'),
    ('#include "window/main_window.h"\n',
     '#include "window/main_window.h"\n\n#include "ui/effects/easy.h"\n'),
    ('u"Telegram"_q : user', 'u"EasyGram"_q : user'),
    ('const QImage &Logo() {\n'
     '\tstatic const auto result = QImage(u":/gui/art/logo_256.png"_q);\n'
     '\treturn result;\n'
     '}\n',
     'const QImage &Logo() {\n'
     '\tstatic const auto base = QImage(u":/gui/art/logo_256.png"_q);\n'
     '\tstatic auto cached = QImage();\n'
     '\tstatic auto cachedColor = -1;\n'
     '\tconst auto color = Ui::Easy::IconColor();\n'
     '\tif (cachedColor != color || cached.isNull()) {\n'
     '\t\tcachedColor = color;\n'
     '\t\tcached = Ui::Easy::RecolorLogo(base);\n'
     '\t}\n'
     '\treturn cached;\n'
     '}\n'),
    ('const QImage &LogoNoMargin() {\n'
     '\tstatic const auto result = QImage(u":/gui/art/logo_256_no_margin.png"_q);\n'
     '\treturn result;\n'
     '}\n',
     'const QImage &LogoNoMargin() {\n'
     '\tstatic const auto base = QImage(u":/gui/art/logo_256_no_margin.png"_q);\n'
     '\tstatic auto cached = QImage();\n'
     '\tstatic auto cachedColor = -1;\n'
     '\tconst auto color = Ui::Easy::IconColor();\n'
     '\tif (cachedColor != color || cached.isNull()) {\n'
     '\t\tcachedColor = color;\n'
     '\t\tcached = Ui::Easy::RecolorLogo(base);\n'
     '\t}\n'
     '\treturn cached;\n'
     '}\n'))
edit(S('window/window_main_menu.cpp'), ('u"Telegram Desktop"_q', 'u"EasyGram"_q'))

# --- 0. Disable stock Telegram auto-updater & hook EasyGram startup updater + live icon color ---
edit(S('core/update_checker.cpp'),
    ('bool UpdaterDisabled() {\n\treturn UpdaterIsDisabled;\n}\n',
     'bool UpdaterDisabled() {\n\treturn true;\n}\n'))
edit(S('core/application.cpp'),
    ('#include "core/application.h"\n',
     '#include "core/application.h"\n\n#include "ui/effects/easy.h"\n#include "window/main_window.h"\n#include <QtGui/QIcon>\n#include <QtGui/QPixmap>\n'),
    ('\tUi::StartCachedCorners();\n',
     '\tUi::StartCachedCorners();\n'
     '\tUi::Easy::ScheduleStartupUpdateCheck();\n'
     '\tUi::Easy::OnIconColorChanged(QCoreApplication::instance(), [this] {\n'
     '\t\ttray().updateIconCounters();\n'
     '\t\tif (const auto w = activeWindow(); w && w->widget()) {\n'
     '\t\t\tw->widget()->setWindowIcon(QIcon(QPixmap::fromImage(Window::Logo())));\n'
     '\t\t}\n'
     '\t});\n'))

# --- 1. 1-click Saved Messages button next to the search bar ---
edit(S('dialogs/dialogs_widget.h'),
    ('\tobject_ptr<Ui::InputField> _search;\n',
     '\tobject_ptr<Ui::InputField> _search;\n\tobject_ptr<Ui::IconButton> _savedMessages;\n'))
edit(S('dialogs/dialogs_widget.cpp'),
    ('#include "dialogs/dialogs_widget.h"\n',
     '#include "dialogs/dialogs_widget.h"\n\n#include "styles/style_menu_icons.h"\n'),
    (', _search(_searchControls, st::dialogsFilter, tr::lng_dlg_filter())\n',
     ', _search(_searchControls, st::dialogsFilter, tr::lng_dlg_filter())\n'
     ', _savedMessages(_searchControls, st::dialogsMenuToggle)\n'),
    ('\t_search->setMimeDataHook([=](\n',
     '\t_savedMessages->setIconOverride(&st::menuIconSavedMessages, &st::menuIconSavedMessages);\n'
     '\t_savedMessages->setAccessibleName(tr::lng_saved_messages(tr::now));\n'
     '\t_savedMessages->setClickedCallback([=] {\n'
     '\t\tcontroller->showPeerHistory(\n'
     '\t\t\tcontroller->session().user(),\n'
     '\t\t\tWindow::SectionShow::Way::ClearStack);\n'
     '\t});\n'
     '\t_savedMessages->setVisible(_layout != Layout::Child);\n'
     '\t_search->setMimeDataHook([=](\n'),
    ('\tconst auto filterRight = st::dialogsFilterSkip\n'
     '\t\t+ st::dialogsFilterPadding.x();\n'
     '\tconst auto filterWidth = std::max(ratiow, smallw)\n'
     '\t\t- filterLeft\n'
     '\t\t- filterRight;\n',
     '\tconst auto savedReserve = (_layout != Layout::Child)\n'
     '\t\t? (_savedMessages->width() + st::dialogsFilterPadding.x())\n'
     '\t\t: 0;\n'
     '\tconst auto filterRight = st::dialogsFilterSkip\n'
     '\t\t+ st::dialogsFilterPadding.x()\n'
     '\t\t+ savedReserve;\n'
     '\tconst auto filterWidth = std::max(ratiow, smallw)\n'
     '\t\t- filterLeft\n'
     '\t\t- filterRight;\n'),
    ('\t_search->setGeometryToLeft(\n'
     '\t\tfilterLeft,\n'
     '\t\tfilterTop,\n'
     '\t\tfilterWidth,\n'
     '\t\t_search->height());\n',
     '\t_search->setGeometryToLeft(\n'
     '\t\tfilterLeft,\n'
     '\t\tfilterTop,\n'
     '\t\tfilterWidth,\n'
     '\t\t_search->height());\n'
     '\t_savedMessages->moveToLeft(\n'
     '\t\tfilterLeft + filterWidth + st::dialogsFilterPadding.x(),\n'
     '\t\tfilterTop + (_search->height() - _savedMessages->height()) / 2);\n'
     '\t_savedMessages->setVisible((_layout != Layout::Child) && (narrowRatio < 0.5));\n'))

# --- 2. Global "Read All" button with confirmation on the left folders rail ---
edit(S('window/window_filters_menu.cpp'),
    ('#include "menu/menu_mark_as_read.h"\n',
     '#include "menu/menu_mark_as_read.h"\n'
     '#include "ui/boxes/confirm_box.h"\n'
     '#include "data/data_folder.h"\n'
     '#include "styles/style_menu_icons.h"\n'),
    ('\t_parent->heightValue(\n'
     '\t) | rpl::on_next([=](int height) {\n'
     '\t\tconst auto width = st::windowFiltersWidth;\n'
     '\t\t_outer.setGeometry({ 0, 0, width, height });\n'
     '\t\t_menu.resizeToWidth(width);\n'
     '\t\t_menu.move(0, 0);\n'
     '\t\t_scroll.setGeometry(\n'
     '\t\t\t{ 0, _menu.height(), width, height - _menu.height() });\n'
     '\t\t_container->resizeToWidth(width);\n'
     '\t\t_container->move(0, 0);\n'
     '\t}, _outer.lifetime());\n',
     '\tconst auto readAll = Ui::CreateChild<Ui::SideBarButton>(\n'
     '\t\t&_outer,\n'
     '\t\tTextWithEntities{ u"Всё"_q },\n'
     '\t\tst::windowFiltersButton);\n'
     '\treadAll->setIconOverride(&st::menuIconMarkRead, &st::menuIconMarkRead);\n'
     '\treadAll->setAccessibleName(u"Прочитать всё"_q);\n'
     '\treadAll->setClickedCallback([=] {\n'
     '\t\t_session->show(Ui::MakeConfirmBox({\n'
     '\t\t\t.text = u"Пометить все чаты, каналы и архив как прочитанные?"_q,\n'
     '\t\t\t.confirmed = [=](Fn<void()> close) {\n'
     '\t\t\t\tconst auto owner = &_session->session().data();\n'
     '\t\t\t\tMarkAsReadMenu::MarkAsReadChatList(owner->chatsList());\n'
     '\t\t\t\tif (const auto archive = owner->folderLoaded(Data::Folder::kId)) {\n'
     '\t\t\t\t\tMarkAsReadMenu::MarkAsReadChatList(archive->chatsList());\n'
     '\t\t\t\t}\n'
     '\t\t\t\tclose();\n'
     '\t\t\t},\n'
     '\t\t\t.confirmText = u"Прочитать всё"_q,\n'
     '\t\t\t.cancelText = u"Отмена"_q,\n'
     '\t\t}));\n'
     '\t});\n'
     '\treadAll->show();\n\n'
     '\t_parent->heightValue(\n'
     '\t) | rpl::on_next([=](int height) {\n'
     '\t\tconst auto width = st::windowFiltersWidth;\n'
     '\t\treadAll->resizeToWidth(width);\n'
     '\t\tconst auto bottom = readAll->height();\n'
     '\t\t_outer.setGeometry({ 0, 0, width, height });\n'
     '\t\t_menu.resizeToWidth(width);\n'
     '\t\t_menu.move(0, 0);\n'
     '\t\treadAll->move(0, height - bottom);\n'
     '\t\t_scroll.setGeometry(\n'
     '\t\t\t{ 0, _menu.height(), width, std::max(0, height - _menu.height() - bottom) });\n'
     '\t\t_container->resizeToWidth(width);\n'
     '\t\t_container->move(0, 0);\n'
     '\t}, _outer.lifetime());\n'))

# --- 3. Android-style 2/3-line chat list view (balanced height, 2-line elision, centered badge) ---
edit(S('dialogs/dialogs_row.cpp'),
    ('#include "dialogs/dialogs_row.h"\n',
     '#include "dialogs/dialogs_row.h"\n\n#include "ui/effects/easy.h"\n'),
    ('\t_height = ((&st == &st::defaultDialogRow) || !_id.history())\n'
     '\t\t? st::defaultDialogRow.height\n'
     '\t\t: anim::interpolate(\n'
     '\t\t\tst.height,\n'
     '\t\t\tst::defaultDialogRow.height,\n'
     '\t\t\tnarrowRatio);\n',
     '\tconst auto easyExtra = Ui::Easy::ThreeLineChatList()\n'
     '\t\t? (st::dialogsTextFont->height - 2)\n'
     '\t\t: 0;\n'
     '\t_height = ((&st == &st::defaultDialogRow) || !_id.history())\n'
     '\t\t? (st::defaultDialogRow.height + easyExtra)\n'
     '\t\t: (anim::interpolate(\n'
     '\t\t\tst.height,\n'
     '\t\t\tst::defaultDialogRow.height,\n'
     '\t\t\tnarrowRatio) + easyExtra);\n'))
edit(S('dialogs/ui/dialogs_layout.cpp'),
    ('#include "dialogs/ui/dialogs_layout.h"\n',
     '#include "dialogs/ui/dialogs_layout.h"\n\n#include "ui/effects/easy.h"\n'),
    ('\t\tconst auto availableWidth = PaintWideCounter(\n'
     '\t\t\tp,\n'
     '\t\t\tcontext,\n'
     '\t\t\tbadgesState,\n'
     '\t\t\ttexttop,\n'
     '\t\t\tnamewidth,\n'
     '\t\t\tdisplayPinnedIcon);\n'
     '\t\tconst auto &color = context.active\n'
     '\t\t\t? st::dialogsTextFgServiceActive\n'
     '\t\t\t: context.selected\n'
     '\t\t\t? st::dialogsTextFgServiceOver\n'
     '\t\t\t: st::dialogsTextFgService;\n'
     '\t\tauto rect = QRect(\n'
     '\t\t\tnameleft,\n'
     '\t\t\ttexttop,\n'
     '\t\t\tavailableWidth,\n'
     '\t\t\tst::dialogsTextFont->height);\n',
     '\t\tconst auto badgeTop = texttop\n'
     '\t\t\t+ (Ui::Easy::ThreeLineChatList()\n'
     '\t\t\t\t? (st::dialogsTextFont->height / 2)\n'
     '\t\t\t\t: 0);\n'
     '\t\tconst auto availableWidth = PaintWideCounter(\n'
     '\t\t\tp,\n'
     '\t\t\tcontext,\n'
     '\t\t\tbadgesState,\n'
     '\t\t\tbadgeTop,\n'
     '\t\t\tnamewidth,\n'
     '\t\t\tdisplayPinnedIcon);\n'
     '\t\tconst auto &color = context.active\n'
     '\t\t\t? st::dialogsTextFgServiceActive\n'
     '\t\t\t: context.selected\n'
     '\t\t\t? st::dialogsTextFgServiceOver\n'
     '\t\t\t: st::dialogsTextFgService;\n'
     '\t\tauto rect = QRect(\n'
     '\t\t\tnameleft,\n'
     '\t\t\ttexttop,\n'
     '\t\t\tavailableWidth,\n'
     '\t\t\tst::dialogsTextFont->height\n'
     '\t\t\t\t* (Ui::Easy::ThreeLineChatList() ? 2 : 1));\n'),
    ('\t\t\t.pausedEmoji = context.paused || On(PowerSaving::kEmojiChat),\n'
     '\t\t\t.pausedSpoiler = context.paused || On(PowerSaving::kChatSpoiler),\n'
     '\t\t\t.elisionLines = 1,\n'
     '\t\t});\n'
     '\t} else if (draft\n',
     '\t\t\t.pausedEmoji = context.paused || On(PowerSaving::kEmojiChat),\n'
     '\t\t\t.pausedSpoiler = context.paused || On(PowerSaving::kChatSpoiler),\n'
     '\t\t\t.elisionLines = Ui::Easy::ThreeLineChatList() ? 2 : 1,\n'
     '\t\t});\n'
     '\t} else if (draft\n'),
    ('\t\t\t\t.pausedEmoji = context.paused || On(PowerSaving::kEmojiChat),\n'
     '\t\t\t\t.pausedSpoiler = context.paused || On(PowerSaving::kChatSpoiler),\n'
     '\t\t\t\t.elisionLines = 1,\n'
     '\t\t\t});\n'
     '\t\t}\n'
     '\t} else if (!item) {\n',
     '\t\t\t\t.pausedEmoji = context.paused || On(PowerSaving::kEmojiChat),\n'
     '\t\t\t\t.pausedSpoiler = context.paused || On(PowerSaving::kChatSpoiler),\n'
     '\t\t\t\t.elisionLines = Ui::Easy::ThreeLineChatList() ? 2 : 1,\n'
     '\t\t\t});\n'
     '\t\t}\n'
     '\t} else if (!item) {\n'))
edit(S('dialogs/dialogs_inner_widget.cpp'),
    ('#include "dialogs/dialogs_inner_widget.h"\n',
     '#include "dialogs/dialogs_inner_widget.h"\n\n#include "ui/effects/easy.h"\n'),
    ('\t_controller->activeChatChanges(\n',
     '\tUi::Easy::OnChatListLinesChanged(this, [=] {\n'
     '\t\t_shownList->updateHeights(_narrowRatio);\n'
     '\t\trefresh();\n'
     '\t\tupdate();\n'
     '\t});\n\n'
     '\t_controller->activeChatChanges(\n'))

# --- 4. Always-available EasyGram custom translator in message context menu ---
edit(S('history/view/history_view_context_menu.cpp'),
    ('#include "boxes/translate_box.h"\n',
     '#include "boxes/translate_box.h"\n#include "ui/effects/easy.h"\n#include "window/main_window.h"\n'),
    ('\t\t\t\t}, &st::menuIconTranslate);\n'
     '\t\t\t}\n'
     '\t\t}\n'
     '\t\tTgw::AddLogAction(result, view, list->controller()->uiShow());\n',
     '\t\t\t\t}, &st::menuIconTranslate);\n'
     '\t\t\t}\n'
     '\t\t\tif (!translate.text.isEmpty()) {\n'
     '\t\t\t\tresult->addAction(\n'
     '\t\t\t\t\tu"Перевести (EasyGram)"_q,\n'
     '\t\t\t\t\t[=] {\n'
     '\t\t\t\t\t\tUi::Easy::TranslateTextDialog(\n'
     '\t\t\t\t\t\t\tlist->controller()->widget(),\n'
     '\t\t\t\t\t\t\ttranslate.text);\n'
     '\t\t\t\t\t},\n'
     '\t\t\t\t\t&st::menuIconTranslate);\n'
     '\t\t\t}\n'
     '\t\t}\n'
     '\t\tTgw::AddLogAction(result, view, list->controller()->uiShow());\n'))

# --- 5. Compact EasyGram panel inside Telegram Settings ---
edit(S('settings/sections/settings_main.cpp'),
    ('#include "settings/sections/settings_main.h"\n',
     '#include "settings/sections/settings_main.h"\n\n#include "ui/effects/easy.h"\n'),
    ('\tbuilder.addSectionButton({\n'
     '\t\t.title = tr::lng_settings_advanced(),\n'
     '\t\t.targetSection = AdvancedId(),\n'
     '\t\t.icon = { &st::menuIconManage },\n'
     '\t\t.keywords = { u"performance"_q, u"proxy"_q, u"experimental"_q },\n'
     '\t});\n',
     '\tbuilder.addSectionButton({\n'
     '\t\t.title = tr::lng_settings_advanced(),\n'
     '\t\t.targetSection = AdvancedId(),\n'
     '\t\t.icon = { &st::menuIconManage },\n'
     '\t\t.keywords = { u"performance"_q, u"proxy"_q, u"experimental"_q },\n'
     '\t});\n\n'
     '\tbuilder.addDivider();\n'
     '\tbuilder.addSkip();\n'
     '\tbuilder.addSubsectionTitle(rpl::single(u"EasyGram"_q));\n'
     '\t{\n'
     '\t\tconst auto threeLines = std::make_shared<rpl::variable<bool>>(\n'
     '\t\t\tUi::Easy::ThreeLineChatList());\n'
     '\t\tbuilder.addButton({\n'
     '\t\t\t.id = u"easygram/chat-list-view"_q,\n'
     '\t\t\t.title = rpl::single(u"Вид списка чатов: 3 строки"_q),\n'
     '\t\t\t.icon = { &st::menuIconChatBubble },\n'
     '\t\t\t.toggled = threeLines->value(),\n'
     '\t\t\t.onClick = [=] {\n'
     '\t\t\t\tconst auto next = !Ui::Easy::ThreeLineChatList();\n'
     '\t\t\t\tUi::Easy::SetThreeLineChatList(next);\n'
     '\t\t\t\t*threeLines = next;\n'
     '\t\t\t},\n'
     '\t\t\t.keywords = { u"easygram"_q, u"chat list"_q, u"android"_q, u"lines"_q },\n'
     '\t\t});\n'
     '\t\tconst auto iconColor = std::make_shared<rpl::variable<int>>(\n'
     '\t\t\tUi::Easy::IconColor());\n'
     '\t\tbuilder.addButton({\n'
     '\t\t\t.id = u"easygram/icon-color"_q,\n'
     '\t\t\t.title = rpl::single(u"Цвет иконки (трей и окно)"_q),\n'
     '\t\t\t.icon = { &st::menuIconPalette },\n'
     '\t\t\t.label = iconColor->value() | rpl::map([](int idx) {\n'
     '\t\t\t\treturn Ui::Easy::IconColorName(idx);\n'
     '\t\t\t}),\n'
     '\t\t\t.onClick = [=] {\n'
     '\t\t\t\tconst auto next = (Ui::Easy::IconColor() + 1) % Ui::Easy::IconColorCount();\n'
     '\t\t\t\tUi::Easy::SetIconColor(next);\n'
     '\t\t\t\t*iconColor = next;\n'
     '\t\t\t},\n'
     '\t\t\t.keywords = { u"easygram"_q, u"icon"_q, u"tray"_q, u"color"_q },\n'
     '\t\t});\n'
     '\t\tconst auto trLang = std::make_shared<rpl::variable<int>>(\n'
     '\t\t\tUi::Easy::TranslateLangIndex());\n'
     '\t\tbuilder.addButton({\n'
     '\t\t\t.id = u"easygram/translate-lang"_q,\n'
     '\t\t\t.title = rpl::single(u"Язык перевода (EasyGram)"_q),\n'
     '\t\t\t.icon = { &st::menuIconTranslate },\n'
     '\t\t\t.label = trLang->value() | rpl::map([](int idx) {\n'
     '\t\t\t\treturn Ui::Easy::TranslateLangName(idx);\n'
     '\t\t\t}),\n'
     '\t\t\t.onClick = [=] {\n'
     '\t\t\t\tconst auto next = (Ui::Easy::TranslateLangIndex() + 1) % Ui::Easy::TranslateLangCount();\n'
     '\t\t\t\tUi::Easy::SetTranslateLangIndex(next);\n'
     '\t\t\t\t*trLang = next;\n'
     '\t\t\t},\n'
     '\t\t\t.keywords = { u"easygram"_q, u"translate"_q, u"language"_q },\n'
     '\t\t});\n'
     '\t\tconst auto autoTr = std::make_shared<rpl::variable<bool>>(\n'
     '\t\t\tUi::Easy::AutoTranslateEnabled());\n'
     '\t\tbuilder.addButton({\n'
     '\t\t\t.id = u"easygram/auto-translate"_q,\n'
     '\t\t\t.title = rpl::single(u"Автоперевод (бета)"_q),\n'
     '\t\t\t.icon = { &st::menuIconTranslate },\n'
     '\t\t\t.toggled = autoTr->value(),\n'
     '\t\t\t.onClick = [=] {\n'
     '\t\t\t\tconst auto next = !Ui::Easy::AutoTranslateEnabled();\n'
     '\t\t\t\tUi::Easy::SetAutoTranslateEnabled(next);\n'
     '\t\t\t\t*autoTr = next;\n'
     '\t\t\t},\n'
     '\t\t\t.keywords = { u"easygram"_q, u"translate"_q, u"auto"_q },\n'
     '\t\t});\n'
     '\t\tbuilder.addButton({\n'
     '\t\t\t.id = u"easygram/check-updates"_q,\n'
     '\t\t\t.title = rpl::single(u"Проверить обновления"_q),\n'
     '\t\t\t.icon = { &st::menuIconSettings },\n'
     '\t\t\t.label = rpl::single(u"v"_q + Ui::Easy::CurrentVersion()),\n'
     '\t\t\t.onClick = [=] {\n'
     '\t\t\t\tUi::Easy::CheckForUpdates(controller->widget(), false);\n'
     '\t\t\t},\n'
     '\t\t\t.keywords = { u"easygram"_q, u"update"_q, u"version"_q },\n'
     '\t\t});\n'
     '\t}\n'
     '\tbuilder.addDividerText(rpl::single(\n'
     '\t\tu"EasyGram v0.3: графитово-оранжевая тема по умолчанию, ровные 3 строки в списке чатов, свой переводчик без Premium и проверка обновлений."_q));\n'))

logo.save(os.path.join(root, 'Resources', 'art'))
theme.apply(os.path.join(root, 'Resources', 'night.tdesktop-theme'))
print('EasyGram applied successfully!')
