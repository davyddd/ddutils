from unittest import IsolatedAsyncioTestCase

from ddutils.feature_flags import FeatureFlagRecord, InMemoryFeatureFlagStorage
from tests.feature_flags.fakes import MemoryFeatureFlagStorage

ON = FeatureFlagRecord(enabled=True)
OFF = FeatureFlagRecord(enabled=False, proportion=0.5)


class TestFeatureFlagStorage(IsolatedAsyncioTestCase):
    async def test_rename_default_is_put_then_delete(self):
        # Arrange
        storage = MemoryFeatureFlagStorage({'old': FeatureFlagRecord(enabled=True)})

        # Act
        await storage.rename('old', 'new', FeatureFlagRecord(enabled=True, proportion=1.0))

        # Assert
        self.assertEqual(storage.records, {'new': FeatureFlagRecord(enabled=True, proportion=1.0)})


class TestInMemoryFeatureFlagStorage(IsolatedAsyncioTestCase):
    async def test_what_is_put_is_what_is_read(self):
        # Arrange
        storage = InMemoryFeatureFlagStorage()

        # Act
        await storage.put('on', ON)
        await storage.put('off', ON)
        await storage.put('off', OFF)

        # Assert: put overwrites; a missing flag is None
        self.assertEqual(await storage.get('on'), ON)
        self.assertEqual(await storage.get('off'), OFF)
        self.assertIsNone(await storage.get('missing'))
        self.assertEqual(await storage.get_map(), {'on': ON, 'off': OFF})

    async def test_get_map_is_a_copy(self):
        # Arrange
        storage = InMemoryFeatureFlagStorage()
        await storage.put('on', ON)

        # Act
        (await storage.get_map()).clear()

        # Assert
        self.assertEqual(await storage.get('on'), ON)

    async def test_delete_reports_whether_the_flag_was_there(self):
        # Arrange
        storage = InMemoryFeatureFlagStorage()
        await storage.put('on', ON)

        # Act & Assert
        self.assertTrue(await storage.delete('on'))
        self.assertFalse(await storage.delete('on'))
        self.assertIsNone(await storage.get('on'))

    async def test_a_new_instance_starts_empty(self):
        # Arrange
        await InMemoryFeatureFlagStorage().put('on', ON)

        # Act & Assert
        self.assertEqual(await InMemoryFeatureFlagStorage().get_map(), {})
