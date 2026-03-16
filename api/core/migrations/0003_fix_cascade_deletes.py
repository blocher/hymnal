# Fix foreign key constraints to use ON DELETE CASCADE.
# The initial migration omitted CASCADE in the generated SQL, causing
# "violates foreign key constraint" errors when deleting hymns/hymnals.

from django.db import migrations


def fix_cascade_constraints(apps, schema_editor):
    """Alter FK constraints to add ON DELETE CASCADE."""
    with schema_editor.connection.cursor() as cursor:
        # Verse -> Hymn: cascade when hymn is deleted
        cursor.execute(
            """
            ALTER TABLE core_verse
            DROP CONSTRAINT IF EXISTS core_verse_hymn_id_ded1c459_fk_core_hymn_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_verse
            ADD CONSTRAINT core_verse_hymn_id_ded1c459_fk_core_hymn_uuid
            FOREIGN KEY (hymn_id) REFERENCES core_hymn(uuid) ON DELETE CASCADE
            DEFERRABLE INITIALLY DEFERRED
        """
        )

        # VerseLine -> Verse: cascade when verse is deleted
        cursor.execute(
            """
            ALTER TABLE core_verseline
            DROP CONSTRAINT IF EXISTS core_verseline_verse_id_c0ab6c37_fk_core_verse_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_verseline
            ADD CONSTRAINT core_verseline_verse_id_c0ab6c37_fk_core_verse_uuid
            FOREIGN KEY (verse_id) REFERENCES core_verse(uuid) ON DELETE CASCADE
            DEFERRABLE INITIALLY DEFERRED
        """
        )

        # Hymn -> Hymnal: cascade when hymnal is deleted
        cursor.execute(
            """
            ALTER TABLE core_hymn
            DROP CONSTRAINT IF EXISTS core_hymn_hymnal_id_bc30d687_fk_core_hymnal_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_hymn
            ADD CONSTRAINT core_hymn_hymnal_id_bc30d687_fk_core_hymnal_uuid
            FOREIGN KEY (hymnal_id) REFERENCES core_hymnal(uuid) ON DELETE CASCADE
            DEFERRABLE INITIALLY DEFERRED
        """
        )


def reverse_cascade_constraints(apps, schema_editor):
    """Restore original constraints without CASCADE (RESTRICT/NO ACTION)."""
    with schema_editor.connection.cursor() as cursor:
        # Verse -> Hymn
        cursor.execute(
            """
            ALTER TABLE core_verse
            DROP CONSTRAINT IF EXISTS core_verse_hymn_id_ded1c459_fk_core_hymn_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_verse
            ADD CONSTRAINT core_verse_hymn_id_ded1c459_fk_core_hymn_uuid
            FOREIGN KEY (hymn_id) REFERENCES core_hymn(uuid)
            DEFERRABLE INITIALLY DEFERRED
        """
        )

        # VerseLine -> Verse
        cursor.execute(
            """
            ALTER TABLE core_verseline
            DROP CONSTRAINT IF EXISTS core_verseline_verse_id_c0ab6c37_fk_core_verse_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_verseline
            ADD CONSTRAINT core_verseline_verse_id_c0ab6c37_fk_core_verse_uuid
            FOREIGN KEY (verse_id) REFERENCES core_verse(uuid)
            DEFERRABLE INITIALLY DEFERRED
        """
        )

        # Hymn -> Hymnal
        cursor.execute(
            """
            ALTER TABLE core_hymn
            DROP CONSTRAINT IF EXISTS core_hymn_hymnal_id_bc30d687_fk_core_hymnal_uuid
        """
        )
        cursor.execute(
            """
            ALTER TABLE core_hymn
            ADD CONSTRAINT core_hymn_hymnal_id_bc30d687_fk_core_hymnal_uuid
            FOREIGN KEY (hymnal_id) REFERENCES core_hymnal(uuid)
            DEFERRABLE INITIALLY DEFERRED
        """
        )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(fix_cascade_constraints, reverse_cascade_constraints),
    ]
