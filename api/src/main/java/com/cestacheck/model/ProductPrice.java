package com.cestacheck.model;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "product_prices")
public class ProductPrice {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "product_name", nullable = false)
    private String productName;

    @Column(name = "product_key", nullable = false)
    private String productKey;

    @Column(nullable = false)
    private String supermarket;

    @Column(nullable = false)
    private BigDecimal price;

    @Column(name = "is_promotional")
    private Boolean isPromotional = false;

    @Column(name = "survey_week", nullable = false)
    private Integer surveyWeek;

    @Column(name = "survey_month", nullable = false)
    private Integer surveyMonth;

    @Column(name = "survey_year", nullable = false)
    private Integer surveyYear;

    private String source;

    @Column(name = "created_at")
    private LocalDateTime createdAt;

    // Getters and setters

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public String getProductName() { return productName; }
    public void setProductName(String productName) { this.productName = productName; }

    public String getProductKey() { return productKey; }
    public void setProductKey(String productKey) { this.productKey = productKey; }

    public String getSupermarket() { return supermarket; }
    public void setSupermarket(String supermarket) { this.supermarket = supermarket; }

    public BigDecimal getPrice() { return price; }
    public void setPrice(BigDecimal price) { this.price = price; }

    public Boolean getIsPromotional() { return isPromotional; }
    public void setIsPromotional(Boolean isPromotional) { this.isPromotional = isPromotional; }

    public Integer getSurveyWeek() { return surveyWeek; }
    public void setSurveyWeek(Integer surveyWeek) { this.surveyWeek = surveyWeek; }

    public Integer getSurveyMonth() { return surveyMonth; }
    public void setSurveyMonth(Integer surveyMonth) { this.surveyMonth = surveyMonth; }

    public Integer getSurveyYear() { return surveyYear; }
    public void setSurveyYear(Integer surveyYear) { this.surveyYear = surveyYear; }

    public String getSource() { return source; }
    public void setSource(String source) { this.source = source; }

    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }
}
