package com.cestacheck.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public class PriceCheckRequest {

    @NotBlank
    private String productKey;

    @NotNull
    @Positive
    private Double priceInformed;

    @NotBlank
    private String supermarket;

    @NotBlank
    private String userId;

    public String getProductKey() { return productKey; }
    public void setProductKey(String productKey) { this.productKey = productKey; }

    public Double getPriceInformed() { return priceInformed; }
    public void setPriceInformed(Double priceInformed) { this.priceInformed = priceInformed; }

    public String getSupermarket() { return supermarket; }
    public void setSupermarket(String supermarket) { this.supermarket = supermarket; }

    public String getUserId() { return userId; }
    public void setUserId(String userId) { this.userId = userId; }
}
