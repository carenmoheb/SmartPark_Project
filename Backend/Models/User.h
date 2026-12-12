#pragma once
#include <string>
#include <stdexcept>

class User
{
private:
    int userId;
    std::string name;
    std::string email;
    std::string role;

public:
    User(int id,
         std::string name,
         std::string email,
         std::string role)
    {
        if (role != "Driver" && role != "Admin")
        {
            throw std::invalid_argument("Invalid user role");
        }

        this->userId = id;
        this->name = name;
        this->email = email;
        this->role = role;
    }

    int getUserId() const
    {
        return userId;
    }

    std::string getName() const
    {
        return name;
    }

    std::string getEmail() const
    {
        return email;
    }

    std::string getRole() const
    {
        return role;
    }

    bool isAdmin() const
    {
        return role == "Admin";
    }
};