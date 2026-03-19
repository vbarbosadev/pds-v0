package com.cestacheck.service;

import com.cestacheck.dto.PriceCheckRequest;
import com.cestacheck.dto.PriceCheckResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.util.List;
import java.util.Map;

@Service
public class PriceAnalysisService {

    private static final Logger log = LoggerFactory.getLogger(PriceAnalysisService.class);

    private final RestClient mlRestClient;

    public PriceAnalysisService(RestClient mlRestClient) {
        this.mlRestClient = mlRestClient;
    }

    public PriceCheckResponse analyze(PriceCheckRequest req) {
        try {
            Map<String, Object> body = Map.of(
                    "product_key", req.getProductKey(),
                    "price_informed", req.getPriceInformed(),
                    "supermarket", req.getSupermarket()
            );

            @SuppressWarnings("unchecked")
            Map<String, Object> pyResponse = mlRestClient.post()
                    .uri("/analyze-price")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(body)
                    .retrieve()
                    .body(Map.class);

            return mapToPriceCheckResponse(pyResponse, req.getPriceInformed());

        } catch (RestClientException e) {
            log.error("ML service unavailable: {}", e.getMessage());
            PriceCheckResponse fallback = new PriceCheckResponse();
            fallback.setProductKey(req.getProductKey());
            fallback.setPriceInformed(req.getPriceInformed());
            fallback.setVerdict("INDISPONIVEL");
            fallback.setMessage("Serviço de análise temporariamente indisponível.");
            return fallback;
        }
    }

    @SuppressWarnings("unchecked")
    public List<Map<String, Object>> listProducts() {
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> response = mlRestClient.get()
                    .uri("/products")
                    .retrieve()
                    .body(Map.class);
            return (List<Map<String, Object>>) response.get("products");
        } catch (RestClientException e) {
            log.error("ML service unavailable: {}", e.getMessage());
            return List.of();
        }
    }

    @SuppressWarnings("unchecked")
    private PriceCheckResponse mapToPriceCheckResponse(Map<String, Object> py, double priceInformed) {
        PriceCheckResponse r = new PriceCheckResponse();
        r.setProductKey((String) py.get("product_key"));
        r.setPriceInformed(priceInformed);
        r.setVerdict((String) py.get("verdict"));
        r.setMessage((String) py.get("message"));

        Object mean = py.get("historical_mean");
        if (mean instanceof Number n) r.setHistoricalMean(n.doubleValue());

        Object std = py.get("historical_std");
        if (std instanceof Number n) r.setHistoricalStd(n.doubleValue());

        Object size = py.get("sample_size");
        if (size instanceof Number n) r.setSampleSize(n.intValue());

        Object range = py.get("price_range");
        if (range instanceof Map<?, ?> rangeMap) {
            r.setPriceRange(Map.of(
                    "cheapBelow", toDouble(rangeMap.get("cheap_below")),
                    "expensiveAbove", toDouble(rangeMap.get("expensive_above"))
            ));
        }
        return r;
    }

    private double toDouble(Object val) {
        if (val instanceof Number n) return n.doubleValue();
        return 0.0;
    }
}
