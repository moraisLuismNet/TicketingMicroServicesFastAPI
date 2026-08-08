from enum import IntEnum


class TicketPriority(IntEnum):
    Low = 0
    Medium = 1
    High = 2
    Critical = 3


class TicketStatus(IntEnum):
    Open = 0
    InProgress = 1
    Resolved = 2
    Closed = 3
    Canceled = 4


class UserRole(IntEnum):
    Customer = 0
    Agent = 1
    Admin = 2
