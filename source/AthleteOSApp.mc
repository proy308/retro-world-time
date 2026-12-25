import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class AthleteOSApp extends Application.AppBase {
    function initialize() {
        AppBase.initialize();
    }

    function onSettingsChanged() as Void {
        WatchUi.requestUpdate();
    }

    function getInitialView() as [WatchUi.Views] or [WatchUi.Views, WatchUi.InputDelegates] {
        return [new AthleteOSView()];
    }
}
