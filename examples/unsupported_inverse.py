from bilt import Implementation, Interface, equation, field, system


@system
class FlowControl(metaclass=Interface):
    requested_flow: float = field()
    capacity: float = field()
    delivered_flow: float = field()


@equation
def limited_flow(requested_flow: float, capacity: float, delivered_flow: float) -> bool:
    if requested_flow > capacity:
        selected = capacity
    else:
        selected = requested_flow
    return delivered_flow == selected


model = Implementation(FlowControl, [limited_flow])
