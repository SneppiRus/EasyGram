/*
EasyGram: everyday 1-click quality-of-life tweaks for Telegram Desktop.
License: GPL-3.0-or-later with OpenSSL exception, same as Telegram Desktop.
*/
#pragma once

#include <QtCore/QString>
#include <functional>

class QImage;
class QObject;
class QWidget;

namespace Ui::Easy {

// Android-style chat list view: false = 2 lines (compact), true = 3 lines.
[[nodiscard]] bool ThreeLineChatList();
void SetThreeLineChatList(bool enabled);
void OnChatListLinesChanged(QObject *context, std::function<void()> callback);

// Dynamic icon color presets for tray, window, and running taskbar icon.
[[nodiscard]] int IconColor();
void SetIconColor(int index);
[[nodiscard]] QString IconColorName(int index);
[[nodiscard]] int IconColorCount();
[[nodiscard]] QImage RecolorLogo(const QImage &base);
void OnIconColorChanged(QObject *context, std::function<void()> callback);

// Custom translator (no Telegram Premium required, local cache).
[[nodiscard]] int TranslateLangIndex();
void SetTranslateLangIndex(int index);
[[nodiscard]] int TranslateLangCount();
[[nodiscard]] QString TranslateLangCode(int index);
[[nodiscard]] QString TranslateLangName(int index);
[[nodiscard]] bool AutoTranslateEnabled();
void SetAutoTranslateEnabled(bool enabled);
void TranslateTextDialog(QWidget *parent, const QString &text);

// GitHub Releases update checker (replaces stock Telegram updater).
[[nodiscard]] QString CurrentVersion();
void CheckForUpdates(QWidget *parent, bool silent);
void ScheduleStartupUpdateCheck();

} // namespace Ui::Easy
