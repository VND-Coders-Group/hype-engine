use bevy_ecs::resource::Resource;
use mcrs_voxel::BlockPos;
use rustc_hash::FxHashSet;

#[derive(Resource, Default, Debug)]
pub struct ProtectedBlocks(FxHashSet<BlockPos>);

impl ProtectedBlocks {
    pub fn insert(&mut self, pos: BlockPos) {
        self.0.insert(pos);
    }

    pub fn remove(&mut self, pos: BlockPos) {
        self.0.remove(&pos);
    }

    #[must_use]
    pub fn contains(&self, pos: BlockPos) -> bool {
        self.0.contains(&pos)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_set_protects_only_the_positions_it_holds() {
        let mut protected = ProtectedBlocks::default();
        let pos = BlockPos::new(3, 4, 5);
        let elsewhere = BlockPos::new(4, 4, 5);

        assert!(!protected.contains(pos), "a default set protects nothing");

        protected.insert(pos);
        assert!(protected.contains(pos), "insert protects the position");
        assert!(
            !protected.contains(elsewhere),
            "a position that was not inserted is not protected"
        );

        protected.remove(pos);
        assert!(!protected.contains(pos), "remove opens the position");
    }
}
