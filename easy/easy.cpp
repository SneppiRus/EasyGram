/*
EasyGram: everyday 1-click quality-of-life tweaks for Telegram Desktop.
License: GPL-3.0-or-later with OpenSSL exception, same as Telegram Desktop.
*/
#include "ui/effects/easy.h"

#include <QtCore/QCoreApplication>
#include <QtCore/QHash>
#include <QtCore/QJsonArray>
#include <QtCore/QJsonDocument>
#include <QtCore/QJsonObject>
#include <QtCore/QObject>
#include <QtCore/QPointer>
#include <QtCore/QRegularExpression>
#include <QtCore/QSettings>
#include <QtCore/QStringLiteral>
#include <QtCore/QTimer>
#include <QtCore/QUrl>
#include <QtCore/QUrlQuery>
#include <QtGui/QClipboard>
#include <QtGui/QDesktopServices>
#include <QtGui/QGuiApplication>
#include <QtGui/QImage>
#include <QtNetwork/QNetworkAccessManager>
#include <QtNetwork/QNetworkReply>
#include <QtNetwork/QNetworkRequest>
#include <QtWidgets/QMessageBox>
#include <QtWidgets/QPushButton>

#include <algorithm>
#include <cmath>
#include <vector>

namespace Ui::Easy {
namespace {

constexpr auto kVersion = "0.3";
constexpr auto kReleasesApi =
	"https://api.github.com/repos/SneppiRus/EasyGram/releases/latest";

struct Listener {
	QPointer<QObject> context;
	std::function<void()> callback;
};

struct ColorPreset {
	const char *name;
	int tr, tg, tb; // top gradient RGB
	int br, bg, bb; // bottom gradient RGB
};

constexpr ColorPreset kPresets[] = {
	{ "Яркий (#FF7A00)",      0xFF, 0x9A, 0x33, 0xF2, 0x65, 0x00 },
	{ "Тёплый (#FF8C1A)",     0xFF, 0xB0, 0x4D, 0xF5, 0x73, 0x00 },
	{ "Глубокий (#FF5E00)",   0xFF, 0x80, 0x2B, 0xE0, 0x46, 0x00 },
	{ "Янтарный (#FFA000)",   0xFF, 0xC0, 0x46, 0xE6, 0x82, 0x00 },
	{ "Коралловый (#FF6B35)", 0xFF, 0x91, 0x62, 0xE8, 0x4D, 0x1A },
};
constexpr int kPresetCount = int(sizeof(kPresets) / sizeof(kPresets[0]));

struct LangPreset {
	const char *code;
	const char *name;
};

constexpr LangPreset kLangs[] = {
	{ "ru", "Русский (ru)" },
	{ "en", "English (en)" },
	{ "uk", "Українська (uk)" },
	{ "de", "Deutsch (de)" },
	{ "es", "Español (es)" },
};
constexpr int kLangCount = int(sizeof(kLangs) / sizeof(kLangs[0]));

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

int &IconColorState() {
	static bool loaded = false;
	static int value = 0;
	if (!loaded) {
		loaded = true;
		value = std::clamp(
			QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
				.value(QStringLiteral("iconColor"), 0)
				.toInt(),
			0,
			kPresetCount - 1);
	}
	return value;
}

int &TranslateLangState() {
	static bool loaded = false;
	static int value = 0;
	if (!loaded) {
		loaded = true;
		value = std::clamp(
			QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
				.value(QStringLiteral("translateLang"), 0)
				.toInt(),
			0,
			kLangCount - 1);
	}
	return value;
}

bool &AutoTranslateState() {
	static bool loaded = false;
	static bool value = false;
	if (!loaded) {
		loaded = true;
		value = QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
			.value(QStringLiteral("autoTranslate"), false)
			.toBool();
	}
	return value;
}

QHash<QString, QString> &TranslationCache() {
	static auto cache = QHash<QString, QString>();
	return cache;
}

std::vector<Listener> &LinesListeners() {
	static auto Result = std::vector<Listener>();
	return Result;
}

std::vector<Listener> &ColorListeners() {
	static auto Result = std::vector<Listener>();
	return Result;
}

void Notify(std::vector<Listener> &list) {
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

QList<int> ParseVersion(const QString &raw) {
	QList<int> parts;
	auto cleaned = raw.trimmed();
	if (cleaned.startsWith(u'v') || cleaned.startsWith(u'V')) {
		cleaned.remove(0, 1);
	}
	const auto re = QRegularExpression(QStringLiteral("\\d+"));
	auto it = re.globalMatch(cleaned);
	while (it.hasNext()) {
		parts.push_back(it.next().captured(0).toInt());
	}
	return parts;
}

bool IsNewerVersion(const QString &remoteTag, const QString &localVer) {
	const auto r = ParseVersion(remoteTag);
	const auto l = ParseVersion(localVer);
	const auto n = std::max(r.size(), l.size());
	for (qsizetype i = 0; i < n; ++i) {
		const auto rv = (i < r.size()) ? r[i] : 0;
		const auto lv = (i < l.size()) ? l[i] : 0;
		if (rv != lv) {
			return rv > lv;
		}
	}
	return false;
}

void ShowTranslationBox(QWidget *parent, const QString &targetCode, const QString &translated) {
	QMessageBox box(parent);
	box.setWindowTitle(QStringLiteral("EasyGram — Перевод (%1)").arg(targetCode.toUpper()));
	box.setText(translated);
	box.setTextInteractionFlags(Qt::TextSelectableByMouse | Qt::TextSelectableByKeyboard);
	auto *copyBtn = box.addButton(QStringLiteral("Копировать"), QMessageBox::ActionRole);
	box.addButton(QStringLiteral("Закрыть"), QMessageBox::AcceptRole);
	box.exec();
	if (box.clickedButton() == copyBtn) {
		if (auto *cb = QGuiApplication::clipboard()) {
			cb->setText(translated);
		}
	}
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
	Notify(LinesListeners());
}

void OnChatListLinesChanged(QObject *context, std::function<void()> callback) {
	if (!context || !callback) {
		return;
	}
	LinesListeners().push_back({ context, std::move(callback) });
}

int IconColor() {
	return IconColorState();
}

void SetIconColor(int index) {
	const auto clamped = std::clamp(index, 0, kPresetCount - 1);
	auto &state = IconColorState();
	if (state == clamped) {
		return;
	}
	state = clamped;
	QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
		.setValue(QStringLiteral("iconColor"), clamped);
	Notify(ColorListeners());
}

QString IconColorName(int index) {
	const auto clamped = std::clamp(index, 0, kPresetCount - 1);
	return QString::fromUtf8(kPresets[clamped].name);
}

int IconColorCount() {
	return kPresetCount;
}

QImage RecolorLogo(const QImage &base) {
	const auto idx = IconColor();
	if (idx == 0 || base.isNull()) {
		return base;
	}
	const auto &preset = kPresets[idx];
	auto image = base.convertToFormat(QImage::Format_ARGB32);
	const auto w = image.width();
	const auto h = image.height();
	for (auto y = 0; y < h; ++y) {
		const auto t = (h > 1) ? (double(y) / (h - 1)) : 0.;
		const auto tr = preset.tr + (preset.br - preset.tr) * t;
		const auto tg = preset.tg + (preset.bg - preset.tg) * t;
		const auto tb = preset.tb + (preset.bb - preset.tb) * t;
		auto line = reinterpret_cast<QRgb*>(image.scanLine(y));
		for (auto x = 0; x < w; ++x) {
			const auto px = line[x];
			const auto a = qAlpha(px);
			if (a == 0) {
				continue;
			}
			const auto r = qRed(px);
			const auto b = qBlue(px);
			if (r > b + 8) {
				const auto whiteMix = std::clamp(double(b) / std::max(1, r), 0., 1.);
				const auto nr = int(std::lround(tr * (1. - whiteMix) + 255. * whiteMix));
				const auto ng = int(std::lround(tg * (1. - whiteMix) + 255. * whiteMix));
				const auto nb = int(std::lround(tb * (1. - whiteMix) + 255. * whiteMix));
				line[x] = qRgba(nr, ng, nb, a);
			}
		}
	}
	return image;
}

void OnIconColorChanged(QObject *context, std::function<void()> callback) {
	if (!context || !callback) {
		return;
	}
	ColorListeners().push_back({ context, std::move(callback) });
}

int TranslateLangIndex() {
	return TranslateLangState();
}

void SetTranslateLangIndex(int index) {
	const auto clamped = std::clamp(index, 0, kLangCount - 1);
	auto &state = TranslateLangState();
	if (state == clamped) {
		return;
	}
	state = clamped;
	QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
		.setValue(QStringLiteral("translateLang"), clamped);
}

int TranslateLangCount() {
	return kLangCount;
}

QString TranslateLangCode(int index) {
	const auto clamped = std::clamp(index, 0, kLangCount - 1);
	return QString::fromLatin1(kLangs[clamped].code);
}

QString TranslateLangName(int index) {
	const auto clamped = std::clamp(index, 0, kLangCount - 1);
	return QString::fromUtf8(kLangs[clamped].name);
}

bool AutoTranslateEnabled() {
	return AutoTranslateState();
}

void SetAutoTranslateEnabled(bool enabled) {
	auto &state = AutoTranslateState();
	if (state == enabled) {
		return;
	}
	state = enabled;
	QSettings(QStringLiteral("SneppiRus"), QStringLiteral("EasyGram"))
		.setValue(QStringLiteral("autoTranslate"), enabled);
}

void TranslateTextDialog(QWidget *parent, const QString &text) {
	const auto trimmed = text.trimmed();
	if (trimmed.isEmpty()) {
		return;
	}
	const auto targetCode = TranslateLangCode(TranslateLangIndex());
	const auto cacheKey = targetCode + u':' + trimmed;
	auto &cache = TranslationCache();
	if (const auto it = cache.constFind(cacheKey); it != cache.constEnd()) {
		ShowTranslationBox(parent, targetCode, it.value());
		return;
	}

	QUrl url(QStringLiteral("https://translate.googleapis.com/translate_a/single"));
	QUrlQuery query;
	query.addQueryItem(QStringLiteral("client"), QStringLiteral("gtx"));
	query.addQueryItem(QStringLiteral("sl"), QStringLiteral("auto"));
	query.addQueryItem(QStringLiteral("tl"), targetCode);
	query.addQueryItem(QStringLiteral("dt"), QStringLiteral("t"));
	query.addQueryItem(QStringLiteral("q"), trimmed);
	url.setQuery(query);

	auto manager = new QNetworkAccessManager(QCoreApplication::instance());
	QNetworkRequest req(url);
	req.setRawHeader("User-Agent", "EasyGram-Translator");
	auto reply = manager->get(req);
	const auto guard = QPointer<QWidget>(parent);

	QObject::connect(reply, &QNetworkReply::finished, manager, [=] {
		reply->deleteLater();
		manager->deleteLater();
		if (reply->error() != QNetworkReply::NoError) {
			QMessageBox::information(
				guard.data(),
				QStringLiteral("EasyGram — Перевод"),
				QStringLiteral("Не удалось перевести: %1").arg(reply->errorString()));
			return;
		}
		const auto doc = QJsonDocument::fromJson(reply->readAll());
		if (!doc.isArray() || doc.array().isEmpty() || !doc.array().at(0).isArray()) {
			QMessageBox::information(
				guard.data(),
				QStringLiteral("EasyGram — Перевод"),
				QStringLiteral("Пустой ответ от переводчика."));
			return;
		}
		QString result;
		const auto segments = doc.array().at(0).toArray();
		for (const auto &seg : segments) {
			if (seg.isArray() && !seg.toArray().isEmpty()) {
				result.append(seg.toArray().at(0).toString());
			}
		}
		if (result.isEmpty()) {
			return;
		}
		TranslationCache().insert(cacheKey, result);
		ShowTranslationBox(guard.data(), targetCode, result);
	});
}

QString CurrentVersion() {
	return QString::fromLatin1(kVersion);
}

void CheckForUpdates(QWidget *parent, bool silent) {
	auto manager = new QNetworkAccessManager(QCoreApplication::instance());
	QNetworkRequest req(QUrl(QString::fromLatin1(kReleasesApi)));
	req.setRawHeader("User-Agent", "EasyGram-Updater");
	req.setRawHeader("Accept", "application/vnd.github+json");
	auto reply = manager->get(req);
	const auto guard = QPointer<QWidget>(parent);
	QObject::connect(reply, &QNetworkReply::finished, manager, [=] {
		reply->deleteLater();
		manager->deleteLater();
		if (reply->error() != QNetworkReply::NoError) {
			if (!silent) {
				QMessageBox::information(
					guard.data(),
					QStringLiteral("EasyGram"),
					QStringLiteral("Не удалось проверить обновления: %1")
						.arg(reply->errorString()));
			}
			return;
		}
		const auto doc = QJsonDocument::fromJson(reply->readAll());
		if (!doc.isObject()) {
			return;
		}
		const auto obj = doc.object();
		const auto tag = obj.value(QStringLiteral("tag_name")).toString();
		const auto htmlUrl = obj.value(QStringLiteral("html_url")).toString();
		const auto localVer = CurrentVersion();
		if (IsNewerVersion(tag, localVer)) {
			QMessageBox box(guard.data());
			box.setWindowTitle(QStringLiteral("Обновление EasyGram"));
			box.setText(QStringLiteral("Доступна новая версия %1 (у вас v%2).")
				.arg(tag, localVer));
			auto *openBtn = box.addButton(
				QStringLiteral("Открыть релиз"),
				QMessageBox::AcceptRole);
			box.addButton(QStringLiteral("Позже"), QMessageBox::RejectRole);
			box.exec();
			if (box.clickedButton() == openBtn && !htmlUrl.isEmpty()) {
				QDesktopServices::openUrl(QUrl(htmlUrl));
			}
		} else if (!silent) {
			QMessageBox::information(
				guard.data(),
				QStringLiteral("EasyGram"),
				QStringLiteral("У вас установлена последняя версия (v%1).")
					.arg(localVer));
		}
	});
}

void ScheduleStartupUpdateCheck() {
	QTimer::singleShot(4500, QCoreApplication::instance(), [] {
		CheckForUpdates(nullptr, true);
	});
}

} // namespace Ui::Easy
