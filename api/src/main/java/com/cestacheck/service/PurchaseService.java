package com.cestacheck.service;

import com.cestacheck.dto.PurchaseRecordRequest;
import com.cestacheck.model.UserPurchase;
import com.cestacheck.repository.UserPurchaseRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@Service
public class PurchaseService {

    private static final Logger log = LoggerFactory.getLogger(PurchaseService.class);

    private final UserPurchaseRepository repo;
    private final RestClient mlRestClient;

    public PurchaseService(UserPurchaseRepository repo, RestClient mlRestClient) {
        this.repo = repo;
        this.mlRestClient = mlRestClient;
    }

    public UserPurchase record(PurchaseRecordRequest req) {
        String verdict = fetchVerdict(req.getProductKey(), req.getPricePaid(), req.getSupermarket());

        UserPurchase purchase = new UserPurchase();
        purchase.setUserId(req.getUserId());
        purchase.setProductKey(req.getProductKey());
        purchase.setProductName(req.getProductName());
        purchase.setSupermarket(req.getSupermarket());
        purchase.setPricePaid(BigDecimal.valueOf(req.getPricePaid()));
        purchase.setPurchasedAt(LocalDateTime.now());
        purchase.setVerdict(verdict);
        purchase.setCreatedAt(LocalDateTime.now());

        return repo.save(purchase);
    }

    public List<UserPurchase> history(String userId) {
        return repo.findByUserIdOrderByPurchasedAtDesc(userId);
    }

    @SuppressWarnings("unchecked")
    private String fetchVerdict(String productKey, double price, String supermarket) {
        try {
            Map<String, Object> body = Map.of(
                    "product_key", productKey,
                    "price_informed", price,
                    "supermarket", supermarket
            );
            @SuppressWarnings("unchecked")
            Map<String, Object> response = mlRestClient.post()
                    .uri("/analyze-price")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(body)
                    .retrieve()
                    .body(Map.class);
            return (String) response.get("verdict");
        } catch (RestClientException e) {
            log.error("ML service unavailable when fetching verdict: {}", e.getMessage());
            return "INDISPONIVEL";
        }
    }
}
