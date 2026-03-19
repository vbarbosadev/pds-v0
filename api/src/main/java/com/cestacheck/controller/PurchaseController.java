package com.cestacheck.controller;

import com.cestacheck.dto.PurchaseRecordRequest;
import com.cestacheck.model.UserPurchase;
import com.cestacheck.service.PurchaseService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/purchases")
public class PurchaseController {

    private final PurchaseService service;

    public PurchaseController(PurchaseService service) {
        this.service = service;
    }

    @PostMapping
    public ResponseEntity<UserPurchase> record(@Valid @RequestBody PurchaseRecordRequest req) {
        return ResponseEntity.ok(service.record(req));
    }

    @GetMapping("/{userId}")
    public ResponseEntity<List<UserPurchase>> history(@PathVariable String userId) {
        return ResponseEntity.ok(service.history(userId));
    }
}
