#![expect(clippy::panic, reason = "a test helper reports a failure by panicking")]

use bevy_app::{App, PluginGroup};
use mcrs_minecraft_survival::{SurvivalPlugins, TavernPlugin};

mod tavern;

#[test]
fn the_group_adds_the_tavern_and_updates_without_it() {
    let mut app = App::new();
    app.add_plugins(SurvivalPlugins);
    app.update();
    assert!(
        app.is_plugin_added::<TavernPlugin>(),
        "SurvivalPlugins adds TavernPlugin"
    );

    let mut without_tavern = App::new();
    without_tavern.add_plugins(SurvivalPlugins.build().disable::<TavernPlugin>());
    without_tavern.update();
    assert!(
        !without_tavern.is_plugin_added::<TavernPlugin>(),
        "a disabled TavernPlugin is not added"
    );
}
