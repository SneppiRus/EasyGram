/*
EasyGram: everyday 1-click quality-of-life tweaks for Telegram Desktop.
License: GPL-3.0-or-later with OpenSSL exception, same as Telegram Desktop.
*/
#pragma once

#include <functional>

class QObject;

namespace Ui::Easy {

// Android-style chat list view: false = 2 lines (compact), true = 3 lines.
[[nodiscard]] bool ThreeLineChatList();
void SetThreeLineChatList(bool enabled);
void OnChatListLinesChanged(QObject *context, std::function<void()> callback);

} // namespace Ui::Easy
