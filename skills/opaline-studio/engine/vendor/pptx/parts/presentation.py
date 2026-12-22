"""Presentation part, the main part in a .pptx package."""

from __future__ import annotations

from typing import IO, TYPE_CHECKING, Iterable

from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import XmlPart
from pptx.opc.packuri import PackURI
from pptx.parts.slide import NotesMasterPart, SlidePart
from pptx.presentation import Presentation
from pptx.util import lazyproperty

if TYPE_CHECKING:
    from pptx.parts.coreprops import CorePropertiesPart
    from pptx.slide import NotesMaster, Slide, SlideLayout, SlideMaster


class PresentationPart(XmlPart):
    """Top level class in object model.

    Represents the contents of the /ppt directory of a .pptx file.
    """

    def add_slide(self, slide_layout: SlideLayout):
        """Return (rId, slide) pair of a newly created blank slide.

        New slide inherits appearance from `slide_layout`.
        """
        partname = self._next_slide_partname
        slide_layout_part = slide_layout.part
        slide_part = SlidePart.new(partname, self.package, slide_layout_part)
        rId = self.relate_to(slide_part, RT.SLIDE)
        return rId, slide_part.slide

    @property
    def core_properties(self) -> CorePropertiesPart:
        """A |CoreProperties| object for the presentation.

        Provides read/write access to the Dublin Core properties of this presentation.
        """
        return self.package.core_properties

    def get_slide(self, slide_id: int) -> Slide | None:
        """Return optional related |Slide| object identified by `slide_id`.

        Returns |None| if no slide with `slide_id` is related to this presentation.
        """
        for sldId in self._element.sldIdLst:
            if sldId.id == slide_id:
                return self.related_part(sldId.rId).slide
        return None

    @lazyproperty
    def notes_master(self) -> NotesMaster:
        """
        Return the |NotesMaster| object for this presentation. If the
        presentation does not have a notes master, one is created from
        a default template. The same single instance is returned on each
        call.
        """
        return self.notes_master_part.notes_master

    @lazyproperty
    def notes_master_part(self) -> NotesMasterPart:
        """Return the |NotesMasterPart| object for this presentation.

        If the presentation does not have a notes master, one is created from a default template.
        The same single instance is returned on each call.
        """
        try:
            return self.part_related_by(RT.NOTES_MASTER)
        except KeyError:
            notes_master_part = NotesMasterPart.create_default(self.package)
            self.relate_to(notes_master_part, RT.NOTES_MASTER)
            return notes_master_part

    @lazyproperty
    def presentation(self):
        """
        A |Presentation| object providing access to the content of this
        presentation.
        """
        return Presentation(self._element, self)

    def related_slide(self, rId: str) -> Slide:
        """Return |Slide| object for related |SlidePart| related by `rId`."""
        return self.related_part(rId).slide

    def related_slide_master(self, rId: str) -> SlideMaster:
        """Return |SlideMaster| object for |SlideMasterPart| related by `rId`."""
        return self.related_part(rId).slide_master

    def rename_slide_parts(self, rIds: Iterable[str]):
        """Assign incrementing partnames to the slide parts identified by `rIds`.

        Partnames are like `/ppt/slides/slide9.xml` and are assigned in the order their id appears
        in the `rIds` sequence. The name portion is always `slide`. The number part forms a
        continuous sequence starting at 1 (e.g. 1, 2, ... 10, ...). The extension is always
        `.xml`.
        """
        for idx, rId in enumerate(rIds):
            slide_part = self.related_part(rId)
            slide_part.partname = PackURI("/ppt/slides/slide%d.xml" % (idx + 1))

    def save(self, path_or_stream: str | IO[bytes]):
        """Save this presentation package to `path_or_stream`.

        `path_or_stream` can be either a path to a filesystem location (a string) or a
        file-like object.
        """
        try:
            self._list_notes_master()
        except Exception:
            pass  # must never stop a save: the deck is then written without the list
        self.package.save(path_or_stream)

    def _list_notes_master(self):
        # Added by the build of Anthropic's remote_cowork sandbox image (its README.md, "python-pptx
        # lists the notes master"). Apple's previews refuse a deck that has a notes master unless
        # p:notesMasterIdLst in ppt/presentation.xml names it.
        import os

        from lxml import etree

        from pptx.oxml.ns import namespaces, qn
        from pptx.oxml.slide import CT_NotesMaster
        from pptx.oxml.xmlchemy import OxmlElement

        def internal(part, reltype):
            return [rel for rel in part.rels.values() if rel.reltype == reltype and not rel.is_external]

        def theme_of(master):
            return [rel.target_part for rel in internal(master.target_part, RT.THEME)][:1]

        notes_masters = internal(self, RT.NOTES_MASTER)
        # PowerPoint checks a notes master only once it is listed, so listing one can make it say that
        # a deck needs repair, though it opened that deck before. So only python-pptx's own is listed.
        if (
            len(notes_masters) != 1
            or os.environ.get("SANDBOX_PPTX_LISTS_NOTES_MASTER") == "0"
            or self._element.find(qn("p:notesMasterIdLst")) is not None
            or self._element.find(qn("p:handoutMasterIdLst")) is not None
            or not (theme := theme_of(notes_masters[0]))
            or theme in map(theme_of, internal(self, RT.SLIDE_MASTER))
            or etree.tostring(notes_masters[0].target_part._element) != etree.tostring(CT_NotesMaster.new_default())
        ):
            return
        id_list = OxmlElement("p:notesMasterIdLst")
        id_list.append(OxmlElement("p:notesMasterId", nsmap=namespaces("p", "r")))
        id_list[0].set(qn("r:id"), notes_masters[0].rId)
        self._element.insert_element_before(id_list, "p:sldIdLst", "p:sldSz", "p:notesSz")

    def slide_id(self, slide_part):
        """Return the slide-id associated with `slide_part`."""
        for sldId in self._element.sldIdLst:
            if self.related_part(sldId.rId) is slide_part:
                return sldId.id
        raise ValueError("matching slide_part not found")

    @property
    def _next_slide_partname(self):
        """Return |PackURI| instance containing next available slide partname."""
        sldIdLst = self._element.get_or_add_sldIdLst()
        partname_str = "/ppt/slides/slide%d.xml" % (len(sldIdLst) + 1)
        return PackURI(partname_str)
