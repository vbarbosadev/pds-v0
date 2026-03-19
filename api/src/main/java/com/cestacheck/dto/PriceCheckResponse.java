package com.cestacheck.dto;

import java.util.Map;

public class PriceCheckResponse {

    private String productKey;
    private Double priceInformed;
    private String verdict;
    private Double historicalMean;
    private Double historicalStd;
    private Integer sampleSize;
    private String message;
    private Map<String, Double> priceRange;

    public String getProductKey() { return productKey; }
    public void setProductKey(String productKey) { this.productKey = productKey; }

    public Double getPriceInformed() { return priceInformed; }
    public void setPriceInformed(Double priceInformed) { this.priceInformed = priceInformed; }

    public String getVerdict() { return verdict; }
    public void setVerdict(String verdict) { this.verdict = verdict; }

    public Double getHistoricalMean() { return historicalMean; }
    public void setHistoricalMean(Double historicalMean) { this.historicalMean = historicalMean; }

    public Double getHistoricalStd() { return historicalStd; }
    public void setHistoricalStd(Double historicalStd) { this.historicalStd = historicalStd; }

    public Integer getSampleSize() { return sampleSize; }
    public void setSampleSize(Integer sampleSize) { this.sampleSize = sampleSize; }

    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }

    public Map<String, Double> getPriceRange() { return priceRange; }
    public void setPriceRange(Map<String, Double> priceRange) { this.priceRange = priceRange; }
}
