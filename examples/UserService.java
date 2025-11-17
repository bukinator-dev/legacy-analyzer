package com.legacy.service;

import java.util.List;
import java.util.ArrayList;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import com.legacy.model.User;
import com.legacy.dao.UserDAO;
import com.legacy.util.Logger;

/**
 * Legacy User Service - needs testing but has no tests
 * This is typical legacy code with database access, business logic mixed together
 */
public class UserService {
    
    private UserDAO userDAO;
    private Connection dbConnection;
    private Logger logger;
    
    public UserService(UserDAO userDAO, Connection dbConnection) {
        this.userDAO = userDAO;
        this.dbConnection = dbConnection;
        this.logger = new Logger();
    }
    
    public User getUserById(int userId) throws Exception {
        logger.info("Getting user by id: " + userId);
        
        if (userId <= 0) {
            throw new IllegalArgumentException("User ID must be positive");
        }
        
        User user = userDAO.findById(userId);
        
        if (user == null) {
            logger.warn("User not found: " + userId);
            return null;
        }
        
        return user;
    }
    
    public List<User> getAllUsers() {
        logger.info("Getting all users");
        
        try {
            List<User> users = userDAO.findAll();
            return users != null ? users : new ArrayList<>();
        } catch (Exception e) {
            logger.error("Error getting users", e);
            return new ArrayList<>();
        }
    }
    
    public boolean createUser(String name, String email) {
        if (name == null || name.isEmpty()) {
            return false;
        }
        
        if (email == null || !email.contains("@")) {
            return false;
        }
        
        try {
            User user = new User();
            user.setName(name);
            user.setEmail(email);
            
            int result = userDAO.insert(user);
            logger.info("User created with ID: " + result);
            
            return result > 0;
        } catch (Exception e) {
            logger.error("Failed to create user", e);
            return false;
        }
    }
    
    public void updateUserEmail(int userId, String newEmail) throws Exception {
        User user = getUserById(userId);
        
        if (user == null) {
            throw new Exception("User not found");
        }
        
        if (newEmail == null || !newEmail.contains("@")) {
            throw new IllegalArgumentException("Invalid email");
        }
        
        user.setEmail(newEmail);
        userDAO.update(user);
        
        logger.info("Updated email for user: " + userId);
    }
    
    public boolean deleteUser(int userId) {
        try {
            User user = getUserById(userId);
            
            if (user == null) {
                return false;
            }
            
            userDAO.delete(userId);
            logger.info("Deleted user: " + userId);
            
            return true;
        } catch (Exception e) {
            logger.error("Failed to delete user", e);
            return false;
        }
    }
    
    public int getUserCount() {
        return userDAO.count();
    }
    
    private boolean isValidEmail(String email) {
        return email != null && email.contains("@") && email.contains(".");
    }
}
