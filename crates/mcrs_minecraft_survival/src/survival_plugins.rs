use bevy_app::{PluginGroup, PluginGroupBuilder};

use crate::tavern::TavernPlugin;

pub struct SurvivalPlugins;

impl PluginGroup for SurvivalPlugins {
    fn build(self) -> PluginGroupBuilder {
        PluginGroupBuilder::start::<Self>().add(TavernPlugin)
    }
}
