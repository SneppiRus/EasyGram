/*
EasyGram: everyday 1-click quality-of-life tweaks for Telegram Desktop.
License: GPL-3.0-or-later with OpenSSL exception, same as Telegram Desktop.
*/
#include "ui/effects/easy.h"

#include <QtCore/QObject>
#include <QtCore/QPointer>
#include <QtCore/QSettings>
#include <QtCore/QStringLiteral>

#include <algorithm>
#include <vector>

namespace Ui::Easy {
namespace {

struct LinesListener {
	QPointer<QObject> context;
	std::function<void()> callback;
};

bool &ThreeLineState() {
	static bool loaded = false;
	static bool value = false;
	if (!loaded) {
		loaded = true;
		value = QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
			.value(QStringLiteral("threeLineChatList"), false)
			.toBool();
	}
	return value;
}

std::vector<LinesListener> &LinesListeners() {
	static auto Result = std::vector<LinesListener>();
	return Result;
}

} // namespace

bool ThreeLineChatList() {
	return ThreeLineState();
}

void SetThreeLineChatList(bool enabled) {
	auto &state = ThreeLineState();
	if (state == enabled) {
		return;
	}
	state = enabled;
	QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
		.setValue(QStringLiteral("threeLineChatList"), enabled);
	auto &list = LinesListeners();
	list.erase(
		std::remove_if(begin(list), end(list), [](const auto &entry) {
			return !entry.context;
		}),
		end(list));
	const auto copy = list;
	for (const auto &entry : copy) {
		if (entry.context && entry.callback) {
			entry.callback();
		}
	}
}

void OnChatListLinesChanged(QObject *context, std::function<void()> callback) {
	if (!context || !callback) {
		return;
	}
	LinesListeners().push_back({ context, std::move(callback) });
}

} // namespace Ui::Easy
