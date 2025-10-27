from . import mf2_classes
from .dom_helpers import (
    get_attr,
    get_children,
    get_img_src_alt,
    get_textContent,
    try_urljoin,
)


def name(el, base_url=''):
    """Find an implied name property

    Args:
      el (bs4.element.Tag): a DOM element

    Returns:
      string: the implied name value
    """
    # if element is img, area, or abbr, use alt attribute
    prop_value = get_attr(el, "alt", check_name=("img", "area", "abbr"))
    if prop_value is not None:
        return prop_value
    
    # otherwise use text content
    return get_textContent(el)


def photo(el, base_url=""):
    """Find an implied photo property

    Args:
      el (bs4.element.Tag): a DOM element
      base_url (string): the base URL to use, to reconcile relative URLs

    Returns:
      string or dictionary: the implied photo value or implied photo as a dictionary with alt value
    """

    def get_photo_child(children):
        "take a list of children and finds a valid child for photo property"

        # if element has one image child use source if exists and img is
        # not root class
        poss_imgs = [c for c in children if c.name == "img"]
        if len(poss_imgs) == 1:
            poss_img = poss_imgs[0]
            if not mf2_classes.root(poss_img.get("class", [])):
                return poss_img

        # if element has one object child use data if exists and object is
        # not root class
        poss_objs = [c for c in children if c.name == "object"]
        if len(poss_objs) == 1:
            poss_obj = poss_objs[0]
            if not mf2_classes.root(poss_obj.get("class", [])):
                return poss_obj

    def resolve_relative_url(prop_value):
        if isinstance(prop_value, dict):
            prop_value["value"] = try_urljoin(base_url, prop_value["value"])
        else:
            prop_value = try_urljoin(base_url, prop_value)
        return prop_value

    # if element is an img use source if exists
    if prop_value := get_img_src_alt(el, base_url):
        return resolve_relative_url(prop_value)

    # if element is an object use data if exists
    if prop_value := get_attr(el, "data", check_name="object"):
        return resolve_relative_url(prop_value)

    # find candidate child or grandchild
    poss_child = None
    children = list(get_children(el))

    poss_child = get_photo_child(children)

    # if no possible child found then look for grandchild if only one child which is not not mf2 root
    if (
        poss_child is None
        and len(children) == 1
        and not mf2_classes.root(children[0].get("class", []))
    ):
        grandchildren = list(get_children(children[0]))
        poss_child = get_photo_child(grandchildren)

    # if a possible child was found parse
    if poss_child is not None:
        # img get src
        if prop_value := get_img_src_alt(poss_child, base_url):
            return resolve_relative_url(prop_value)

        # object get data
        if prop_value := get_attr(poss_child, "data", check_name="object"):
            return resolve_relative_url(prop_value)


def url(el, base_url=""):
    """Find an implied url property

    Args:
      el (bs4.element.Tag): a DOM element
      base_url (string): the base URL to use, to reconcile relative URLs

    Returns:
      string: the implied url value
    """

    def get_url_child(children):
        "take a list of children and finds a valid child for url property"

        # if element has one <a> child use if not root class
        poss_as = [c for c in children if c.name == "a"]
        if len(poss_as) == 1:
            poss_a = poss_as[0]
            if not mf2_classes.root(poss_a.get("class", [])):
                return poss_a

        # if element has one area child use if not root class
        poss_areas = [c for c in children if c.name == "area"]
        if len(poss_areas) == 1:
            poss_area = poss_areas[0]
            if not mf2_classes.root(poss_area.get("class", [])):
                return poss_area

    # if element is a <a> or area use its href if exists
    prop_value = get_attr(el, "href", check_name=("a", "area"))
    if prop_value is not None:  # an empty href is valid
        return try_urljoin(base_url, prop_value)

    # find candidate child or grandchild
    poss_child = None
    children = list(get_children(el))

    poss_child = get_url_child(children)

    # if no possible child found then look for grandchild if only one child which is not mf2 root
    if (
        poss_child is None
        and len(children) == 1
        and not mf2_classes.root(children[0].get("class", []))
    ):
        grandchildren = list(get_children(children[0]))
        poss_child = get_url_child(grandchildren)

    # if a possible child was found parse
    if poss_child is not None:
        prop_value = get_attr(poss_child, "href", check_name=("a", "area"))
        if prop_value is not None:  # an empty href is valid
            return try_urljoin(base_url, prop_value)
