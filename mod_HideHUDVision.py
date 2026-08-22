# -*- coding: utf-8 -*-
import BigWorld
import Keys
from debug_utils import LOG_NOTE, LOG_CURRENT_EXCEPTION
from gui import InputHandler
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.framework.managers.containers import VIEW_SEARCH_CRITERIA
from gui.Scaleform.framework.managers.loaders import SFViewLoadParams
from frameworks.wulf.gui_constants import WindowLayer
from gui.Scaleform.genConsts.HANGAR_ALIASES import HANGAR_ALIASES
from helpers import dependency
from skeletons.gui.app_loader import IAppLoader
from skeletons.gui.shared.utils import IHangarSpace
from PlayerEvents import g_playerEvents
from gui.shared import g_eventBus, events, EVENT_BUS_SCOPE

try:
    from gui.modsSettingsApi import g_modsSettingsApi, templates
    _hasMSA = True
except ImportError:
    _hasMSA = False

AUTHOR = 'KRYSYS'
NAME = 'HideHUDVision'
VERSION = '1.0.0'
DESCRIPTION = 'Hide hangar UI by pressing a hotkey'
SUPPORT_URL = ''

_MOD_LINKAGE = 'KRYSYS_HideHUDVision'

_DEFAULT_SETTINGS = {
    'enabled': True,
    'language': 0,
    'hotkey': [Keys.KEY_F12],
    'hideHeader': True,
    'hideMessengerBar': True,
    'hideMarker': True,
}

_L10N_LANG = None

_L10N_DATA = {
    'ru': {
        'modDisplayName': u'Скрытие интерфейса',
        'language': u'Язык',
        'language_tooltip': u'{HEADER}Язык{/HEADER}{BODY}Язык обновляется после перезахода в настройки{/BODY}',
        'hotkey_toggle': u'Горячая клавиша для скрытия интерфейса',
        'hide_header': u'Скрывать верхнюю панель',
        'hide_messenger': u'Скрывать панель чата',
        'hide_marker': u'Скрывать маркер танка',
    },
    'en': {
        'modDisplayName': 'Hide HUD Vision',
        'language': 'Language',
        'language_tooltip': '{HEADER}Language{/HEADER}{BODY}Language changes after reopening settings{/BODY}',
        'hotkey_toggle': 'Hotkey to toggle UI',
        'hide_header': 'Hide header bar',
        'hide_messenger': 'Hide messenger bar',
        'hide_marker': 'Hide vehicle marker',
    },
    'be': {
        'modDisplayName': u'Схаванне інтэрфейсу',
        'language': u'Мова',
        'language_tooltip': u'{HEADER}Мова{/HEADER}{BODY}Мова зяўляецца пасля паўторнага адкрыцця наладак{/BODY}',
        'hotkey_toggle': u'Гарачая клявіша для схавання інтэрфейсу',
        'hide_header': u'Схаваць верхнюю панэль',
        'hide_messenger': u'Схаваць панэль чата',
        'hide_marker': u'Схаваць маркер танка',
    },
    'kk': {
        'modDisplayName': u'Интерфейсті жасыру',
        'language': u'Тіл',
        'language_tooltip': u'{HEADER}Тіл{/HEADER}{BODY}Тіл бағдарлауды қайта ашқанда өзгереді{/BODY}',
        'hotkey_toggle': u'Интерфейсті жасыру пернесі',
        'hide_header': u'Жоғарғы панелді жасыру',
        'hide_messenger': u'Чат панелін жасыру',
        'hide_marker': u'Таңқы маркерін жасыру',
    },
    'uk': {
        'modDisplayName': u'Приховування інтерфейсу',
        'language': u'Мова',
        'language_tooltip': u'{HEADER}Мова{/HEADER}{BODY}Мова оновлюється після повторного відкриття налаштувань{/BODY}',
        'hotkey_toggle': u'Гаряча клавіша для приховування інтерфейсу',
        'hide_header': u'Приховувати верхню панель',
        'hide_messenger': u'Приховувати панель чату',
        'hide_marker': u'Приховувати маркер танка',
    },
    'pl': {
        'modDisplayName': u'Ukrywanie interfejsu',
        'language': u'Język',
        'language_tooltip': u'{HEADER}Język{/HEADER}{BODY}Język zmienia się po ponownym otwarciu ustawień{/BODY}',
        'hotkey_toggle': u'Klawisz skrótu do przełączania interfejsu',
        'hide_header': u'Ukrywaj pasek nagłówka',
        'hide_messenger': u'Ukrywaj pasek czatu',
        'hide_marker': u'Ukrywaj znacznik pojazdu',
    },
    'cs': {
        'modDisplayName': u'Skryvání rozhraní',
        'language': u'Jazyk',
        'language_tooltip': u'{HEADER}Jazyk{/HEADER}{BODY}Jazyk se změní po znovuotevření nastavení{/BODY}',
        'hotkey_toggle': u'Klávesová zkratka pro přepnutí rozhraní',
        'hide_header': u'Skrývat horní panel',
        'hide_messenger': u'Skrývat panel chatu',
        'hide_marker': u'Skrývat značku vozidla',
    },
    'de': {
        'modDisplayName': u'Interface ausblenden',
        'language': u'Sprache',
        'language_tooltip': u'{HEADER}Sprache{/HEADER}{BODY}Sprache wird nach erneutem Öffnen der Einstellungen geändert{/BODY}',
        'hotkey_toggle': u'Tastenkombination zum Umschalten der Anzeige',
        'hide_header': u'Kopfzeile ausblenden',
        'hide_messenger': u'Chat-Leiste ausblenden',
        'hide_marker': u'Fahrzeugmarkierung ausblenden',
    },
}

_isUIHidden = False
_isInitialized = False
_callbackId = None
_rehideCallbackId = None
_rehideIndex = 0
_hangarPatches = {}
_hangarPatchedId = None
_vpPatches = {}
_lobbyPatches = {}
_vpClassPatched = False
_settings = dict(_DEFAULT_SETTINGS)

_ALWAYS_HIDDEN_COMPONENTS = [
    HANGAR_ALIASES.AMMUNITION_PANEL,
    HANGAR_ALIASES.VEHICLE_PARAMETERS,
    HANGAR_ALIASES.RESEARCH_PANEL,
    HANGAR_ALIASES.CREW_PANEL_INJECT,
    HANGAR_ALIASES.AMMUNITION_PANEL_INJECT,
    HANGAR_ALIASES.DAILY_QUEST_WIDGET,
    HANGAR_ALIASES.ENTRIES_CONTAINER,
    HANGAR_ALIASES.CAROUSEL_EVENT_ENTRY_HOLDER,
]

_REHIDE_DELAYS = [0.05, 0.15, 0.3, 0.5, 0.8, 1.2, 2.0]

_WULF_WHITELIST = frozenset([
    'waiting',
    'lobby',
    'ModsListApiButton',
    'ModsListApiPopover',
    'ModsSettingsApiWindow',
    'modsSettingsHotkeyContextMenuHandler',
])

_LANG_OPTIONS = [u'Русский', u'Беларуская', u'Қазақша', u'Українська', u'Polski', u'Čeština', u'Deutsch', 'English']
_LANG_CODES = ['ru', 'be', 'kk', 'uk', 'pl', 'cs', 'de', 'en']
_LANG_DEFAULT = 0


def _getLangCode():
    global _L10N_LANG
    if _L10N_LANG is not None:
        return _L10N_LANG
    idx = _settings.get('language', _LANG_DEFAULT)
    if isinstance(idx, int) and 0 <= idx < len(_LANG_CODES):
        _L10N_LANG = _LANG_CODES[idx]
    else:
        _L10N_LANG = 'en'
    return _L10N_LANG


def _l10n(key, default=''):
    lang = _getLangCode()
    data = _L10N_DATA.get(lang, {})
    if key in data:
        return data[key]
    data = _L10N_DATA.get('en', {})
    return data.get(key, default)


def _createTemplate():
    displayName = _l10n('modDisplayName', 'Hide HUD Vision')
    if not displayName:
        displayName = 'Hide HUD Vision'
    return {
        'modDisplayName': displayName,
        'enabled': True,
        'settingsVersion': 8,
        'column1': [
            templates.createDropdown(
                text=_l10n('language', 'Language'),
                varName='language',
                options=_LANG_OPTIONS,
                value=_settings.get('language', _LANG_DEFAULT),
                tooltip=_l10n('language_tooltip', '{HEADER}Language{/HEADER}{BODY}Language changes after reopening settings{/BODY}')
            ),
            templates.createHotkey(
                text=_l10n('hotkey_toggle', 'Hotkey to toggle UI'),
                varName='hotkey',
                value=[Keys.KEY_F12]
            ),
        ],
        'column2': [
            templates.createCheckbox(
                text=_l10n('hide_header', 'Hide header bar'),
                varName='hideHeader',
                value=True
            ),
            templates.createCheckbox(
                text=_l10n('hide_messenger', 'Hide messenger bar'),
                varName='hideMessengerBar',
                value=True
            ),
            templates.createCheckbox(
                text=_l10n('hide_marker', 'Hide vehicle marker'),
                varName='hideMarker',
                value=True
            ),
        ]
    }


def _onSettingsChanged(linkage, newSettings):
    global _settings, _L10N_LANG
    oldLang = _settings.get('language', _LANG_DEFAULT)
    _settings = newSettings
    newLang = _settings.get('language', _LANG_DEFAULT)
    if oldLang != newLang:
        _L10N_LANG = None
        try:
            newTemplate = _createTemplate()
            g_modsSettingsApi.state['templates'][_MOD_LINKAGE] = newTemplate
            g_modsSettingsApi.saveState()
        except Exception:
            pass


def _checkHotkey(event):
    hotkey = _settings.get('hotkey', [Keys.KEY_F12])
    if _hasMSA:
        try:
            return g_modsSettingsApi.checkKeyset(hotkey) and not event.isRepeatedEvent()
        except Exception:
            pass
    if event.isRepeatedEvent():
        return False
    if not hotkey:
        return False
    for key in hotkey:
        if not BigWorld.isKeyDown(key):
            return False
    return True


def init():
    global _isUIHidden, _isInitialized, _callbackId, _hangarPatches, _hangarPatchedId
    global _rehideCallbackId, _rehideIndex, _vpPatches, _lobbyPatches, _vpClassPatched, _settings
    _isUIHidden = False
    _isInitialized = False
    _hangarPatches = {}
    _hangarPatchedId = None
    _vpPatches = {}
    _lobbyPatches = {}
    _vpClassPatched = False
    _rehideCallbackId = None
    _rehideIndex = 0
    if _hasMSA:
        try:
            _settings = g_modsSettingsApi.setModTemplate(
                linkage=_MOD_LINKAGE,
                template=_createTemplate(),
                callback=_onSettingsChanged
            ) or dict(_DEFAULT_SETTINGS)
            saved_lang = _settings.get('language', _LANG_DEFAULT)
            if saved_lang != _LANG_DEFAULT:
                _L10N_LANG = None
                g_modsSettingsApi.state['templates'][_MOD_LINKAGE] = _createTemplate()
                g_modsSettingsApi.saveState()
        except Exception:
            _settings = dict(_DEFAULT_SETTINGS)
    _callbackId = BigWorld.callback(3.0, _delayedInit)
    g_playerEvents.onAccountBecomePlayer += _onAccountBecomePlayer


def fini():
    global _callbackId, _rehideCallbackId
    if _callbackId is not None:
        BigWorld.cancelCallback(_callbackId)
        _callbackId = None
    if _rehideCallbackId is not None:
        BigWorld.cancelCallback(_rehideCallbackId)
        _rehideCallbackId = None
    if _isInitialized:
        InputHandler.g_instance.onKeyDown -= _handleKeyDown
        try:
            from CurrentVehicle import g_currentVehicle
            g_currentVehicle.onChanged -= _onVehicleChanged
        except Exception:
            pass
        try:
            dependency.instance(IHangarSpace).onVehicleChanged -= _onHangarVehicleChanged
        except Exception:
            pass
    if _isUIHidden:
        _applyShow()
    _unpatchVPClass()
    g_playerEvents.onAccountBecomePlayer -= _onAccountBecomePlayer


def _onAccountBecomePlayer():
    if not _isInitialized:
        _doInit()


def _delayedInit():
    global _isInitialized, _callbackId
    _callbackId = None
    _doInit()


def _doInit():
    global _isInitialized
    try:
        InputHandler.g_instance.onKeyDown += _handleKeyDown
        from CurrentVehicle import g_currentVehicle
        g_currentVehicle.onChanged += _onVehicleChanged
        dependency.instance(IHangarSpace).onVehicleChanged += _onHangarVehicleChanged
        _patchVPClass()
        _isInitialized = True
        LOG_NOTE('[HideHUDVision] ready (MSA: %s)' % ('yes' if _hasMSA else 'no'))
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _handleKeyDown(event):
    global _isUIHidden
    try:
        if not _settings.get('enabled', True):
            return
        if _checkHotkey(event):
            _isUIHidden = not _isUIHidden
            if _isUIHidden:
                _applyHide()
            else:
                _applyShow()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _onVehicleChanged():
    if _isUIHidden:
        _scheduleRehide()


def _onHangarVehicleChanged():
    if _isUIHidden:
        _scheduleRehide()


def _scheduleRehide():
    global _rehideIndex, _rehideCallbackId
    _rehideIndex = 0
    if _rehideCallbackId is not None:
        BigWorld.cancelCallback(_rehideCallbackId)
    _rehideCallbackId = BigWorld.callback(_REHIDE_DELAYS[0], _doRehideStep)


def _cancelRehide():
    global _rehideIndex, _rehideCallbackId
    if _rehideCallbackId is not None:
        BigWorld.cancelCallback(_rehideCallbackId)
        _rehideCallbackId = None
    _rehideIndex = 0


def _doRehideStep():
    global _rehideIndex, _rehideCallbackId
    _rehideCallbackId = None
    if not _isUIHidden:
        return
    _rehide()
    _rehideIndex += 1
    if _rehideIndex < len(_REHIDE_DELAYS) and _isUIHidden:
        _rehideCallbackId = BigWorld.callback(_REHIDE_DELAYS[_rehideIndex], _doRehideStep)


def _getCm():
    try:
        app = dependency.instance(IAppLoader).getApp()
        if app is None:
            return None
        return app.containerManager
    except Exception:
        return None


def _getHangarView(cm):
    try:
        return cm.getView(WindowLayer.SUB_VIEW, {VIEW_SEARCH_CRITERIA.VIEW_ALIAS: VIEW_ALIAS.LOBBY_HANGAR})
    except Exception:
        return None


def _getLobbyView(cm):
    try:
        return cm.getView(WindowLayer.VIEW)
    except Exception:
        return None


def _setFlashVisible(obj, visible):
    try:
        if obj is not None and hasattr(obj, 'flashObject') and obj._isDAAPIInited():
            obj.flashObject.visible = visible
    except Exception:
        pass


def _patchHangarMethods(hangarView):
    global _hangarPatches, _hangarPatchedId
    if hangarView is None:
        return
    vid = id(hangarView)
    if _hangarPatches and _hangarPatchedId == vid:
        return
    _hangarPatches = {}
    _hangarPatchedId = vid
    for m in ['as_setControlsVisibleS', 'as_setVisibleS', 'as_updateHangarComponentsS']:
        try:
            orig = getattr(hangarView, m)
            if orig is not None:
                _hangarPatches[m] = orig
                if m == 'as_updateHangarComponentsS':
                    def _blocked(*args, **kwargs):
                        if _isUIHidden and len(args) >= 2:
                            showComponents, hideComponents = args[0], args[1]
                            hideComponents = list(hideComponents) + list(showComponents)
                            args = ([], hideComponents) + args[2:]
                        _orig = _hangarPatches.get(m)
                        if _orig:
                            _orig(*args, **kwargs)
                    setattr(hangarView, m, _blocked)
                else:
                    def _blocked(value, _orig=orig):
                        if _isUIHidden and value:
                            return
                        _orig(value)
                    setattr(hangarView, m, _blocked)
        except Exception:
            pass


def _unpatchHangarMethods(hangarView):
    global _hangarPatches, _hangarPatchedId
    if hangarView is None:
        return
    for m, orig in _hangarPatches.items():
        try:
            setattr(hangarView, m, orig)
        except Exception:
            pass
    _hangarPatches = {}
    _hangarPatchedId = None


def _resetHangarPatches():
    global _hangarPatches, _hangarPatchedId
    _hangarPatches = {}
    _hangarPatchedId = None


def _patchVehiclePreview(vp):
    global _vpPatches
    if vp is None:
        return
    vid = id(vp)
    if _vpPatches and _vpPatches.get('_vid') == vid:
        return
    _vpPatches = {'_vid': vid}
    for m in ['as_setDataS', 'as_setTabsDataS', 'as_setTopPanelS', 'as_setBottomPanelS']:
        try:
            orig = getattr(vp, m)
            if orig is not None:
                _vpPatches[m] = orig
                def _blocked(*args, **kwargs):
                    if _isUIHidden:
                        return
                    _orig = _vpPatches.get(m)
                    if _orig:
                        _orig(*args, **kwargs)
                setattr(vp, m, _blocked)
        except Exception:
            pass


def _unpatchVehiclePreview(vp):
    global _vpPatches
    if vp is None:
        return
    for m, orig in _vpPatches.items():
        if m == '_vid':
            continue
        try:
            setattr(vp, m, orig)
        except Exception:
            pass
    _vpPatches = {}


def _patchVPClass():
    global _vpClassPatched
    if _vpClassPatched:
        return
    try:
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.vehicle_preview import VehiclePreview
        orig_populate = VehiclePreview._populate
        def _newPopulate(self):
            orig_populate(self)
            if _isUIHidden:
                try:
                    if self._isDAAPIInited():
                        self.flashObject.visible = False
                        self.flashObject.alpha = 0
                except Exception:
                    pass
                _patchVehiclePreview(self)
        VehiclePreview._populate = _newPopulate
        VehiclePreview._orig_populate = orig_populate
        _vpClassPatched = True
        LOG_NOTE('[HideHUDVision] patched VehiclePreview class')
    except Exception as e:
        LOG_NOTE('[HideHUDVision] patch VP class failed: %s' % e)


def _unpatchVPClass():
    global _vpClassPatched
    if not _vpClassPatched:
        return
    try:
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.vehicle_preview import VehiclePreview
        if hasattr(VehiclePreview, '_orig_populate'):
            VehiclePreview._populate = VehiclePreview._orig_populate
            delattr(VehiclePreview, '_orig_populate')
    except Exception:
        pass
    _vpClassPatched = False


def _patchLobbyMethods(lobbyView):
    global _lobbyPatches
    if lobbyView is None or _lobbyPatches:
        return
    for m in ['as_setHeaderVisibleS', 'as_setSubContainerItemsVisibilityS']:
        try:
            orig = getattr(lobbyView, m)
            if orig is not None:
                _lobbyPatches[m] = orig
                if m == 'as_setHeaderVisibleS':
                    def _blocked(visible, ignoreTopOffset, _orig=orig):
                        if _isUIHidden and visible:
                            return
                        _orig(visible, ignoreTopOffset)
                    setattr(lobbyView, m, _blocked)
                else:
                    def _blocked(visible, _orig=orig):
                        if _isUIHidden and visible:
                            return
                        _orig(visible)
                    setattr(lobbyView, m, _blocked)
        except Exception:
            pass


def _unpatchLobbyMethods(lobbyView):
    global _lobbyPatches
    if lobbyView is None:
        return
    for m, orig in _lobbyPatches.items():
        try:
            setattr(lobbyView, m, orig)
        except Exception:
            pass
    _lobbyPatches = {}


def _hideHeader(lobbyView):
    if lobbyView is None or not _settings.get('hideHeader', True):
        return
    if not _lobbyPatches:
        _patchLobbyMethods(lobbyView)
    try:
        if hasattr(lobbyView, '_isDAAPIInited') and lobbyView._isDAAPIInited():
            lobbyView.as_setHeaderVisibleS(False, False)
    except Exception:
        pass
    try:
        g_eventBus.handleEvent(
            events.LobbyHeaderEvent(
                events.LobbyHeaderEvent.TOGGLE_VISIBILITY,
                ctx={'visible': False, 'ignoreTopOffset': False}),
            EVENT_BUS_SCOPE.LOBBY)
    except Exception:
        pass


def _showHeader(lobbyView):
    if lobbyView is None or not _settings.get('hideHeader', True):
        return
    _unpatchLobbyMethods(lobbyView)
    try:
        if hasattr(lobbyView, '_isDAAPIInited') and lobbyView._isDAAPIInited():
            lobbyView.as_setHeaderVisibleS(True, False)
    except Exception:
        pass
    try:
        g_eventBus.handleEvent(
            events.LobbyHeaderEvent(
                events.LobbyHeaderEvent.TOGGLE_VISIBILITY,
                ctx={'visible': True, 'ignoreTopOffset': False}),
            EVENT_BUS_SCOPE.LOBBY)
    except Exception:
        pass


def _hideMessengerBar(lobbyView):
    if lobbyView is None or not _settings.get('hideMessengerBar', True):
        return
    try:
        messengerBar = lobbyView.getComponent(VIEW_ALIAS.MESSENGER_BAR)
        if messengerBar is not None and hasattr(messengerBar, '_isDAAPIInited') and messengerBar._isDAAPIInited():
            messengerBar.flashObject.alpha = 0
    except Exception:
        pass


def _showMessengerBar(lobbyView):
    if lobbyView is None or not _settings.get('hideMessengerBar', True):
        return
    try:
        messengerBar = lobbyView.getComponent(VIEW_ALIAS.MESSENGER_BAR)
        if messengerBar is not None and hasattr(messengerBar, '_isDAAPIInited') and messengerBar._isDAAPIInited():
            messengerBar.flashObject.alpha = 1
    except Exception:
        pass


def _hideHangarComponents(cm):
    hangarView = _getHangarView(cm)
    if hangarView is None:
        return
    if not _hangarPatches:
        _patchHangarMethods(hangarView)
    for alias in _ALWAYS_HIDDEN_COMPONENTS:
        try:
            comp = hangarView.getComponent(alias)
            _setFlashVisible(comp, False)
        except Exception:
            pass
    try:
        if hangarView._isDAAPIInited():
            hangarView.flashObject.as_setControlsVisible(False)
    except Exception:
        pass
    try:
        if hangarView._isDAAPIInited():
            hangarView.flashObject.as_setVisible(False)
    except Exception:
        pass


def _showWulfWindows():
    try:
        from skeletons.gui.impl import IGuiLoader
        guiLoader = dependency.instance(IGuiLoader)
        for w in guiLoader.windowsManager.findWindows(lambda w: True):
            try:
                alias = None
                if hasattr(w, 'loadParams') and hasattr(w.loadParams, 'viewKey'):
                    alias = w.loadParams.viewKey.alias
                if alias == VIEW_ALIAS.LOBBY_VEHICLE_MARKER_VIEW:
                    if not _settings.get('hideMarker', True):
                        continue
                    try:
                        w.visible = True
                    except Exception:
                        pass
                    for attr in ('content', '_Window__view', '__view', 'view', '_view'):
                        try:
                            v = getattr(w, attr)
                            if v is not None:
                                if hasattr(v, 'flashObject') and v.flashObject is not None:
                                    try:
                                        if hasattr(v, '_isDAAPIInited') and v._isDAAPIInited():
                                            v.flashObject.visible = True
                                            v.flashObject.alpha = 1
                                    except Exception:
                                        pass
                                for attr2 in dir(v):
                                    if 'isMarkerDisabled' in attr2:
                                        setattr(v, attr2, False)
                                        break
                                for attr2 in dir(v):
                                    if 'updateAllMarkersVisibility' in attr2:
                                        getattr(v, attr2)()
                                        break
                                break
                        except Exception:
                            pass
                    continue
                if alias is not None and alias not in _WULF_WHITELIST:
                    try:
                        w.visible = True
                    except Exception:
                        pass
                    for attr in ('content', '_Window__view', '__view', 'view', '_view'):
                        try:
                            v = getattr(w, attr)
                            if v is not None:
                                if hasattr(v, 'flashObject') and v.flashObject is not None:
                                    try:
                                        if hasattr(v, '_isDAAPIInited') and v._isDAAPIInited():
                                            v.flashObject.visible = True
                                            v.flashObject.alpha = 1
                                    except Exception:
                                        pass
                                if type(v).__name__ == 'VehiclePreview':
                                    pass
                                try:
                                    for compAlias in v.getComponents():
                                        try:
                                            comp = v.getComponent(compAlias)
                                            _setFlashVisible(comp, True)
                                        except Exception:
                                            pass
                                except Exception:
                                    pass
                                break
                        except Exception:
                            pass
            except Exception:
                pass
    except Exception:
        pass


def _hideWulfWindows():
    try:
        from skeletons.gui.impl import IGuiLoader
        guiLoader = dependency.instance(IGuiLoader)
        for w in guiLoader.windowsManager.findWindows(lambda w: True):
            try:
                alias = None
                if hasattr(w, 'loadParams') and hasattr(w.loadParams, 'viewKey'):
                    alias = w.loadParams.viewKey.alias
                if alias == VIEW_ALIAS.LOBBY_VEHICLE_MARKER_VIEW:
                    if not _settings.get('hideMarker', True):
                        continue
                    try:
                        w.visible = False
                    except Exception:
                        pass
                    for attr in ('content', '_Window__view', '__view', 'view', '_view'):
                        try:
                            v = getattr(w, attr)
                            if v is not None:
                                if hasattr(v, 'flashObject') and v.flashObject is not None:
                                    try:
                                        if hasattr(v, '_isDAAPIInited') and v._isDAAPIInited():
                                            v.flashObject.visible = False
                                            v.flashObject.alpha = 0
                                    except Exception:
                                        pass
                                for attr2 in dir(v):
                                    if 'isMarkerDisabled' in attr2:
                                        setattr(v, attr2, True)
                                        break
                                for attr2 in dir(v):
                                    if 'updateAllMarkersVisibility' in attr2:
                                        getattr(v, attr2)()
                                        break
                                break
                        except Exception:
                            pass
                    continue
                if alias is not None and alias not in _WULF_WHITELIST:
                    try:
                        w.visible = False
                    except Exception:
                        pass
                    for attr in ('content', '_Window__view', '__view', 'view', '_view'):
                        try:
                            v = getattr(w, attr)
                            if v is not None:
                                if hasattr(v, 'flashObject') and v.flashObject is not None:
                                    try:
                                        if hasattr(v, '_isDAAPIInited') and v._isDAAPIInited():
                                            v.flashObject.visible = False
                                            v.flashObject.alpha = 0
                                    except Exception:
                                        pass
                                if type(v).__name__ == 'VehiclePreview':
                                    pass
                                try:
                                    for compAlias in v.getComponents():
                                        try:
                                            comp = v.getComponent(compAlias)
                                            _setFlashVisible(comp, False)
                                        except Exception:
                                            pass
                                except Exception:
                                    pass
                                break
                        except Exception:
                            pass
            except Exception:
                pass
    except Exception:
        pass


def _rehide():
    try:
        cm = _getCm()
        if cm is None:
            return
        hangarView = _getHangarView(cm)
        if hangarView is not None:
            vid = id(hangarView)
            if _hangarPatchedId != vid:
                _patchHangarMethods(hangarView)
            for alias in _ALWAYS_HIDDEN_COMPONENTS:
                try:
                    comp = hangarView.getComponent(alias)
                    _setFlashVisible(comp, False)
                except Exception:
                    pass
            try:
                if hangarView._isDAAPIInited():
                    hangarView.flashObject.as_setControlsVisible(False)
            except Exception:
                pass
            try:
                if hangarView._isDAAPIInited():
                    hangarView.flashObject.as_setVisible(False)
            except Exception:
                pass
        _hideWulfWindows()
        lobbyView = _getLobbyView(cm)
        _hideHeader(lobbyView)
        _hideMessengerBar(lobbyView)
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _applyHide():
    try:
        cm = _getCm()
        if cm is None:
            return
        _hideHangarComponents(cm)
        _hideWulfWindows()
        lobbyView = _getLobbyView(cm)
        _hideHeader(lobbyView)
        _hideMessengerBar(lobbyView)
        LOG_NOTE('[HideHUDVision] HIDE COMPLETE')
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _applyShow():
    _cancelRehide()
    try:
        cm = _getCm()
        if cm is None:
            return
        _unpatchHangarMethods(_getHangarView(cm))
        _resetHangarPatches()
        _unpatchVPClass()
        _showWulfWindows()
        lobbyView = _getLobbyView(cm)
        _showHeader(lobbyView)
        _showMessengerBar(lobbyView)
        hangarView = _getHangarView(cm)
        if hangarView is not None:
            try:
                cm.destroyViews(VIEW_ALIAS.LOBBY_HANGAR)
                LOG_NOTE('[HideHUDVision] hangar view destroyed, dispatching showHangar')
            except Exception:
                LOG_CURRENT_EXCEPTION()
            try:
                g_eventBus.handleEvent(
                    events.LoadViewEvent(SFViewLoadParams(VIEW_ALIAS.LOBBY_HANGAR)),
                    scope=EVENT_BUS_SCOPE.LOBBY)
            except Exception:
                LOG_CURRENT_EXCEPTION()
        LOG_NOTE('[HideHUDVision] SHOW COMPLETE')
    except Exception:
        LOG_CURRENT_EXCEPTION()
