package com.legacy.payment;

import java.math.BigDecimal;
import java.util.Date;
import com.legacy.model.Payment;
import com.legacy.model.PaymentResult;
import com.legacy.gateway.PaymentGateway;
import com.legacy.validator.CardValidator;
import com.legacy.service.NotificationService;

/**
 * Payment processor with multiple dependencies
 * Complex business logic that needs thorough testing
 */
public class PaymentProcessor {
    
    private PaymentGateway paymentGateway;
    private CardValidator cardValidator;
    private NotificationService notificationService;
    private BigDecimal minimumAmount;
    
    public PaymentProcessor(PaymentGateway gateway, CardValidator validator, 
                           NotificationService notificationService) {
        this.paymentGateway = gateway;
        this.cardValidator = validator;
        this.notificationService = notificationService;
        this.minimumAmount = new BigDecimal("0.01");
    }
    
    public PaymentResult processPayment(String cardNumber, BigDecimal amount, 
                                       String currency) throws PaymentException {
        
        // Validation
        if (amount.compareTo(minimumAmount) < 0) {
            throw new PaymentException("Amount too small");
        }
        
        if (!cardValidator.isValid(cardNumber)) {
            throw new PaymentException("Invalid card number");
        }
        
        // Process payment
        Payment payment = new Payment();
        payment.setCardNumber(maskCardNumber(cardNumber));
        payment.setAmount(amount);
        payment.setCurrency(currency);
        payment.setTimestamp(new Date());
        
        PaymentResult result = paymentGateway.charge(payment);
        
        // Send notification
        if (result.isSuccess()) {
            notificationService.sendPaymentConfirmation(result.getTransactionId(), amount);
        } else {
            notificationService.sendPaymentFailure(cardNumber, result.getErrorMessage());
        }
        
        return result;
    }
    
    public PaymentResult refund(String transactionId, BigDecimal amount) {
        if (transactionId == null || transactionId.isEmpty()) {
            PaymentResult result = new PaymentResult();
            result.setSuccess(false);
            result.setErrorMessage("Invalid transaction ID");
            return result;
        }
        
        PaymentResult result = paymentGateway.refund(transactionId, amount);
        
        if (result.isSuccess()) {
            notificationService.sendRefundConfirmation(transactionId, amount);
        }
        
        return result;
    }
    
    public boolean verifyPayment(String transactionId) {
        PaymentResult result = paymentGateway.getTransaction(transactionId);
        return result != null && result.isSuccess();
    }
    
    private String maskCardNumber(String cardNumber) {
        if (cardNumber == null || cardNumber.length() < 4) {
            return "****";
        }
        
        String lastFour = cardNumber.substring(cardNumber.length() - 4);
        return "************" + lastFour;
    }
    
    public void setMinimumAmount(BigDecimal amount) {
        this.minimumAmount = amount;
    }
    
    public BigDecimal getMinimumAmount() {
        return this.minimumAmount;
    }
}

class PaymentException extends Exception {
    public PaymentException(String message) {
        super(message);
    }
}
