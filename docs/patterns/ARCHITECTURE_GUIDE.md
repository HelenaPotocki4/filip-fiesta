# Software Architecture Patterns Guide

**Domain**: Software Architecture & Design Patterns\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides software architecture patterns, design principles, and structural guidance for building well-architected applications.

**Target Audience**: GitHub Copilot AI agents making architectural decisions and implementing design patterns

**Related Guides**:

- **Database**: See `DATABASE_GUIDE.md` for data layer architecture
- **Testing**: See `TESTING_GUIDE.md` for testable architecture patterns
- **Modern Patterns**: See main instructions for language-specific modern patterns

**Key Topics**:

- Architecture patterns (Layered, Clean, Microservices, MVC/MVVM, Hexagonal)
- Design patterns (Repository, Service, Factory, Observer, Strategy, Command, Singleton)
- Multi-layer architecture
- Separation of concerns
- Dependency injection
- SOLID principles

______________________________________________________________________

## System Architecture

<!-- TODO: Customize this section based on your architecture pattern -->

### Architecture Pattern: {{ARCHITECTURE_PATTERN}}

**Common Patterns:**

- **Layered Architecture**: Presentation → Business Logic → Data Access → Database
- **Clean Architecture**: Entities → Use Cases → Interface Adapters → Frameworks
- **Microservices**: Independent services communicating via API
- **MVC/MVVM**: Model-View-Controller or Model-View-ViewModel
- **Three-Tier**: Presentation Tier → Application Tier → Data Tier
- **Hexagonal**: Core domain surrounded by adapters (ports and adapters)

### Generic Multi-Layer Architecture

**Example for {{ARCHITECTURE_PATTERN}}:**

1. **Presentation Layer**: UI components, views, controllers
1. **Business Logic Layer**: Services, use cases, domain logic
1. **Data Access Layer**: Repositories, ORM, database queries
1. **Infrastructure Layer**: External services, file system, logging

### Design Patterns to Use

<!-- TODO: Customize with patterns relevant to your project -->

- **Repository Pattern** for data access abstraction
- **Service Pattern** for business logic encapsulation
- **Dependency Injection** for testability and loose coupling
- **Factory Pattern** for object creation
- **Observer Pattern** for event-driven updates
- **Strategy Pattern** for algorithm selection
- **Command Pattern** for operation encapsulation
- **Singleton Pattern** for shared resources (use sparingly)

**Example for Python:**

```python
# Repository Pattern
class UserRepository:
    def __init__(self, db):
        self.db = db
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter_by(id=user_id).first()
    
    def save(self, user: User) -> None:
        self.db.add(user)
        self.db.commit()

# Service Pattern
class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    def register_user(self, username: str, password: str) -> User:
        # Business logic here
        user = User(username=username)
        user.set_password(password)
        self.user_repo.save(user)
        return user
```

**Example for C#:**

```csharp
// Repository Pattern
public interface IUserRepository
{
    User GetById(int userId);
    void Save(User user);
}

public class UserRepository : IUserRepository
{
    private readonly DbContext _context;
    
    public UserRepository(DbContext context)
    {
        _context = context;
    }
    
    public User GetById(int userId)
    {
        return _context.Users.Find(userId);
    }
    
    public void Save(User user)
    {
        _context.Users.Add(user);
        _context.SaveChanges();
    }
}

// Service Pattern with Dependency Injection
public class UserService
{
    private readonly IUserRepository _userRepository;
    
    public UserService(IUserRepository userRepository)
    {
        _userRepository = userRepository;
    }
    
    public User RegisterUser(string username, string password)
    {
        var user = new User { Username = username };
        user.SetPassword(password);
        _userRepository.Save(user);
        return user;
    }
}
```

**Example for AL Language:**

```al
// Service Pattern in AL Language
codeunit 50100 "User Management Service"
{
    procedure RegisterUser(Username: Text[50]; Password: Text[250]): Integer
    var
        User: Record "User Table";
    begin
        User.Init();
        User.Username := Username;
        User.SetPassword(Password);
        User.Insert(true);
        exit(User."User ID");
    end;
    
    procedure GetUserById(UserId: Integer; var User: Record "User Table"): Boolean
    begin
        exit(User.Get(UserId));
    end;
}
```

______________________________________________________________________
